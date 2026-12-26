"""Offline, disposable LoRA control. Never accepts a dataset, model path or transcript."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
from tempfile import mkdtemp
from time import perf_counter

SEED=5001
STEPS=12
MID=6
BASE="fixture/integer-qwen2-tiny-v2"
LOCK=Path(__file__).resolve().parents[1]/"docs/coach-roadmap/v5/requirements-win311.txt"
DATA=[("read tone a","label one"),("read tone b","label two"),
      ("teach one","play tone a"),("teach two","play tone b")]
DEV=[("read tone a again","label one"),("teach two again","play tone b")]
ROOT=Path("runs5/rehearsals").resolve()
TEMPLATE="{% for message in messages %}{{ message['role'] + ' ' + message['content'] + ' <end> ' }}{% endfor %}{% if add_generation_prompt %}{{ 'assistant ' }}{% endif %}"


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def config(device: str) -> dict:
    return dict(base=BASE,device=device,seed=SEED,steps=STEPS,accumulation=2,microbatch=1,
                revision=digest(Path(__file__).read_bytes()),lock=digest(LOCK.read_bytes()),
                dataset=digest(json.dumps([DATA,DEV,TEMPLATE]).encode()),fixture=True,deployable=False)


def write(path: Path,value: object) -> None:
    with path.open("x",encoding="utf8") as f:
        json.dump(value,f,indent=2,allow_nan=False)


def gpu_check() -> dict:
    raw=subprocess.check_output(["nvidia-smi","--query-gpu=memory.free,temperature.gpu",
                                 "--format=csv,noheader,nounits"],text=True,timeout=5)
    free,temp=map(int,raw.strip().split(","))
    if free<3072 or temp>=75:
        raise RuntimeError("GPU budget")
    return dict(free=free,temp=temp)


def guard(device: str) -> None:
    if device=="cuda":
        if os.environ.get("DAW_GPU_REHEARSAL")!="1":
            raise PermissionError("Local CUDA rehearsal requires opt-in")
        if len(subprocess.check_output(["ollama","ps"],text=True,timeout=5).strip().splitlines())!=1:
            raise RuntimeError("Ollama already active")
        gpu_check()


def worker(folder: Path,device: str,stage: str) -> None:
    if not folder.is_relative_to(ROOT) or folder.parent!=ROOT:
        raise ValueError("wrong namespace")
    manifest=config(device)
    if json.loads((folder/"manifest.json").read_bytes())!=manifest:
        raise ValueError("wrong configuration")
    if shutil.disk_usage(folder).free<512*2**20:
        raise OSError("disk margin")
    guard(device)
    start=perf_counter()
    import torch
    from tokenizers import Tokenizer
    from tokenizers.models import WordLevel
    from tokenizers.pre_tokenizers import WhitespaceSplit
    from transformers import Qwen2Config,Qwen2ForCausalLM,PreTrainedTokenizerFast
    from peft import LoraConfig,get_peft_model,get_peft_model_state_dict,set_peft_model_state_dict
    from safetensors.torch import load_file,save_file

    random.seed(SEED)
    torch.set_num_threads(1)
    torch.manual_seed(SEED)
    cuda=device=="cuda"
    if cuda:
        if not torch.cuda.is_available():
            raise RuntimeError("no CUDA")
        torch.cuda.set_per_process_memory_fraction(.16)
        torch.cuda.reset_peak_memory_stats()
    torch.use_deterministic_algorithms(True)
    vocab="<pad> <unk> <end> user assistant read tone a b label one two teach play again".split()
    raw=Tokenizer(WordLevel(dict(zip(vocab,range(len(vocab)))),unk_token="<unk>"))
    raw.pre_tokenizer=WhitespaceSplit()
    tok=PreTrainedTokenizerFast(tokenizer_object=raw,pad_token="<pad>",unk_token="<unk>",eos_token="<end>",chat_template=TEMPLATE)
    def encode(prompt: str,answer: str) -> tuple:
        messages=[dict(role="user",content=prompt)]
        prefix=tok.apply_chat_template(messages,add_generation_prompt=True)
        ids=tok.apply_chat_template(messages+[dict(role="assistant",content=answer)])
        if (ids[:len(prefix)]!=prefix or len(ids)>32 or len(ids)<=len(prefix)+1
                or ids[-1]!=tok.eos_token_id or tok.unk_token_id in ids):
            raise ValueError("invalid target mask")
        x=torch.tensor([ids],device=device)
        y=x.clone()
        y[:,:len(prefix)]=-100
        return x,y
    train=[encode(*row) for row in DATA]
    dev=[encode(*row) for row in DEV]
    cfg=Qwen2Config(vocab_size=32,hidden_size=64,intermediate_size=128,num_hidden_layers=2,
        num_attention_heads=4,num_key_value_heads=2,max_position_embeddings=64,
        bos_token_id=2,eos_token_id=2,pad_token_id=0,use_cache=False,attn_implementation="eager")
    model=Qwen2ForCausalLM(cfg)
    # Normal-distribution kernels may differ by a float bit between platforms.
    # Integer draws and exact binary scaling give the fixture a portable identity.
    generator=torch.Generator(device="cpu").manual_seed(SEED)
    with torch.no_grad():
        for name,param in sorted(model.named_parameters()):
            if param.ndim>1:
                values=torch.randint(-35,36,param.shape,generator=generator,dtype=torch.int32)
                param.copy_(values.float()/1024)
            elif name.endswith(".bias"):
                param.zero_()
            else:
                param.fill_(1)
    temp=folder/stage
    temp.mkdir()
    if cuda:
        from transformers import BitsAndBytesConfig
        from peft import prepare_model_for_kbit_training
        from bitsandbytes.nn import Linear4bit
        original=temp/"base"
        model.save_pretrained(original,safe_serialization=True)
        quant=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type="nf4",bnb_4bit_compute_dtype=torch.bfloat16)
        model=Qwen2ForCausalLM.from_pretrained(original,local_files_only=True,trust_remote_code=False,
              use_safetensors=True,quantization_config=quant,device_map={"":0},attn_implementation="eager")
        if not any(isinstance(m,Linear4bit) and m.weight.device.type=="cuda" and
                   m.weight.quant_state is not None for m in model.modules()):
            raise RuntimeError("missing NF4 weights")
        model=prepare_model_for_kbit_training(model,use_gradient_checkpointing=True,
                                             gradient_checkpointing_kwargs={"use_reentrant":False})
    lora=LoraConfig(r=4,lora_alpha=8,lora_dropout=0.0,bias="none",target_modules=["q_proj","v_proj"],task_type="CAUSAL_LM")
    model=get_peft_model(model,lora)
    params={k:v for k,v in model.named_parameters() if v.requires_grad}
    if not params or not all("lora_" in k for k in params):
        raise RuntimeError("unexpected trainable base")
    def base_hash() -> str:
        return digest(b"".join(v.detach().cpu().contiguous().view(torch.uint8).numpy().tobytes()
                               for k,v in model.named_parameters() if "lora_" not in k))
    def adapter() -> dict:
        return {k:v.detach().cpu().clone() for k,v in get_peft_model_state_dict(model,save_embedding_layers=False).items()}
    def scores() -> list[float]:
        model.eval()
        with torch.no_grad():
            return [float(model(input_ids=x,labels=y).loss) for x,y in dev]
    frozen=base_hash()
    initial=adapter()
    baseline=scores()
    optimizer=torch.optim.AdamW(list(params.values()),lr=.005,foreach=False)
    scheduler=torch.optim.lr_scheduler.StepLR(optimizer,step_size=4,gamma=.9)
    step=0
    if stage in ("resume","reload"):
        source=folder/("stop" if stage=="resume" else "resume")
        meta=json.loads((source/"step.json").read_bytes())
        file=source/"state.safetensors"
        if (meta["config"]!=manifest or meta["base_hash"]!=frozen or meta["sha256"]!=digest(file.read_bytes())
                or meta["step"]!=(MID if stage=="resume" else STEPS)):
            raise ValueError("stale checkpoint")
        tensors=load_file(file)
        weights={k:tensors["adapter."+k] for k in initial}
        if stage=="reload":
            file=source/"fixture-only.safetensors"
            if meta["adapter_sha256"]!=digest(file.read_bytes()):
                raise ValueError("adapter checksum")
            standalone=load_file(file)
            if set(standalone)!=set(weights) or any(not torch.equal(v,weights[k]) for k,v in standalone.items()):
                raise ValueError("wrong standalone weights")
            weights=standalone
        set_peft_model_state_dict(model,weights)
        if any(not torch.equal(weights[k],v) for k,v in adapter().items()):
            raise RuntimeError("reload mismatch")
        step=meta["step"]
        for name,p in params.items():
            optimizer.state[p]={key:tensors["optim."+name+"."+key].to("cpu" if key=="step" else device)
                                for key in ("step","exp_avg","exp_avg_sq")}
        scheduler.load_state_dict(meta["scheduler"])
        optimizer.param_groups[0]["lr"]=scheduler.get_last_lr()[0]
        torch.set_rng_state(tensors["rng"])
        if cuda:
            torch.cuda.set_rng_state(tensors["cuda_rng"])
    losses=[]
    observations=[]
    target=MID if stage=="stop" else STEPS
    while step<target:
        if cuda:
            observations.append(gpu_check())
        model.train()
        optimizer.zero_grad(set_to_none=True)
        loss_sum=0.
        for j in range(2):
            x,y=train[(step*2+j)%len(train)]
            loss=model(input_ids=x,labels=y).loss/2
            if not torch.isfinite(loss):
                raise ValueError("nonfinite loss")
            loss.backward()
            loss_sum+=float(loss.detach())
        torch.nn.utils.clip_grad_norm_(list(params.values()),1.,error_if_nonfinite=True)
        optimizer.step()
        scheduler.step()
        step+=1
        losses.append(loss_sum)
    final=scores()
    with model.disable_adapter():
        rollback=scores()
    trained=adapter()
    if frozen!=base_hash() or baseline!=rollback or not any(not torch.equal(v,initial[k]) for k,v in trained.items()):
        raise RuntimeError("base, rollback or adapter invariant failed")
    data={"adapter."+k:v for k,v in trained.items()}
    data["rng"]=torch.get_rng_state()
    if cuda:
        data["cuda_rng"]=torch.cuda.get_rng_state()
    for name,param in params.items():
        for k,v in optimizer.state[param].items():
            data["optim."+name+"."+k]=v.cpu().contiguous()
    save_file(data,temp/"state.safetensors")
    save_file(trained,temp/"fixture-only.safetensors",metadata={"fixture":json.dumps({"deployable":False,"base":BASE},sort_keys=True)})
    write(temp/"step.json",dict(config=manifest,base_hash=frozen,step=step,loss=losses,baseline=baseline,
        final=final,rollback=rollback,sha256=digest((temp/"state.safetensors").read_bytes()),
        adapter_sha256=digest((temp/"fixture-only.safetensors").read_bytes()),
        scheduler=scheduler.state_dict(),seconds=perf_counter()-start,torch=torch.__version__,
        device=torch.cuda.get_device_name() if cuda else "cpu",samples=observations,
        peak_bytes=torch.cuda.max_memory_allocated() if cuda else None,
        predicted_tokens=sum(int((y!=-100).sum()) for x,y in train),rank=4,alpha=8))


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device",choices=["cpu","cuda"],default="cpu")
    parser.add_argument("--stage",choices=["continuous","stop","resume","reload"],help=argparse.SUPPRESS)
    parser.add_argument("--folder",type=Path,help=argparse.SUPPRESS)
    args=parser.parse_args()
    if args.stage:
        worker(args.folder.resolve(),args.device,args.stage)
        return
    guard(args.device)
    ROOT.mkdir(parents=True,exist_ok=True)
    folder=Path(mkdtemp(prefix=args.device+"-",dir=ROOT))
    print(folder,flush=True)
    write(folder/"manifest.json",config(args.device))
    env=dict(os.environ,HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",
        OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",TOKENIZERS_PARALLELISM="false",CUBLAS_WORKSPACE_CONFIG=":4096:8",
        CUDA_VISIBLE_DEVICES="0" if args.device=="cuda" else "-1",PYTHONHASHSEED=str(SEED))
    stages={}
    for stage in ("continuous","stop","resume","reload"):
        with (folder/(stage+".log")).open("xb") as log:
            result=subprocess.run([sys.executable,"-m","tools.rehearsal5","--device",args.device,
                "--stage",stage,"--folder",str(folder)],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=150)
        print(stage,result.returncode,flush=True)
        if result.returncode:
            raise SystemExit(1)
        stages[stage]=json.loads((folder/stage/"step.json").read_bytes())
    hashes={digest((folder/stage/"fixture-only.safetensors").read_bytes()) for stage in ("continuous","resume","reload")}
    if (len(hashes)!=1 or stages["continuous"]["loss"]!=stages["stop"]["loss"]+stages["resume"]["loss"]
            or stages["resume"]["final"]!=stages["reload"]["final"]):
        raise RuntimeError("non-reproducible")
    write(folder/"verified.json",dict(status="PASS",config=config(args.device),adapter=hashes.pop(),
                                     baseline=stages["continuous"]["baseline"],final=stages["resume"]["final"]))
    print("PASS fixture only",flush=True)


if __name__=="__main__":
    main()
