"""Private worker for the pinned Qwen checkpoint. No network, remote code or pickle."""
from __future__ import annotations

import argparse
from collections import defaultdict
from collections.abc import Iterator
from contextlib import contextmanager
from hashlib import file_digest
import json
import math
from pathlib import Path
import shutil
from time import perf_counter

from . import base62
from .rehearsal5 import guard,gpu_check,write,SEED,LOCK

PROFILES={"cpu":{"sequence":256,"accumulation":2,"bits":32,"device":"cpu"},
          "rtx5060":{"sequence":384,"accumulation":4,"bits":4,"device":"cuda"},
          "linux3090":{"sequence":1024,"accumulation":8,"bits":4,"device":"cuda","plan_only":True},
          "linux4090":{"sequence":1024,"accumulation":8,"bits":4,"device":"cuda","plan_only":True}}
CONTROLS=[
    dict(task="intent",genre="control",messages=[
        dict(role="system",content="Chọn thao tác âm nhạc bằng JSON."),
        dict(role="user",content="Em muốn nghe lại vòng vừa rồi."),
        dict(role="assistant",content='{"action":"listen"}')]),
    dict(task="teaching",genre="control",messages=[
        dict(role="system",content="Giải thích một bước trong FL Studio."),
        dict(role="user",content="Em làm một vòng bốn ô."),
        dict(role="assistant",content="Em muốn thử nghe phần nào trước?"),
        dict(role="user",content="Chỗ chuyển vào ô ba."),
        dict(role="assistant",content="Đặt mốc Playlist ở đầu ô ba. Nghe từ cuối ô hai rồi thử lại với click.")])]


def checksum(path: Path) -> str:
    if path.is_symlink():
        raise ValueError("unexpected link")
    with path.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()


def encode(tokenizer,thread: list[dict],limit: int) -> tuple[list[int],list[int]]:
    """No packing. Mask system, user, previous assistant turns and trailing whitespace."""
    if len(thread)<3 or len(thread)%2==0:
        raise ValueError("invalid turns")
    for i,msg in enumerate(thread):
        role="system" if i==0 else "user" if i%2 else "assistant"
        if (set(msg)!={"role","content"} or msg["role"]!=role or not msg["content"].strip()
                or any(t in msg["content"] for t in [*tokenizer.all_special_tokens,"<think>","</think>"])):
            raise ValueError("invalid message")
    prefix=tokenizer.apply_chat_template(thread[:-1],tokenize=True,add_generation_prompt=True,enable_thinking=False)
    ids=tokenizer.apply_chat_template(thread,tokenize=True,add_generation_prompt=False,enable_thinking=False)
    if ids[:len(prefix)]!=prefix and hasattr(tokenizer,"encode"):
        # A no-thinking generation prefix may include an empty reasoning block.
        # Never learn the block. Require an exact answer suffix in the rendered chat.
        answer=tokenizer.encode(thread[-1]["content"],add_special_tokens=False)
        index=len(ids)-1-ids[::-1].index(tokenizer.eos_token_id)
        offset=index-len(answer)
        if (not answer or ids[offset:index]!=answer or prefix[:offset]!=ids[:offset]
                or tokenizer.decode(prefix[offset:]).strip()!="<think>\n\n</think>"):
            raise ValueError("unexpected chat template")
        ids=prefix+ids[offset:]
    if ids[:len(prefix)]!=prefix or len(ids)>limit:
        raise ValueError("template mismatch or truncation")
    end=ids.index(tokenizer.eos_token_id,len(prefix))+1
    if end<=len(prefix)+1 or tokenizer.decode(ids[len(prefix):end-1])!=thread[-1]["content"]:
        raise ValueError("empty or modified answer")
    return ids,[-100]*len(prefix)+ids[len(prefix):end]+[-100]*(len(ids)-end)


def identity(profile: str,freeze: str,base: str="0.5b") -> dict:
    spec=base62.REGISTRY[base]
    return dict(model=spec["name"],revision=spec["revision"],profile=profile,
                architecture=spec["architecture"],modules=spec["modules"],thinking=False,
                settings=PROFILES[profile],freeze=freeze,seed=SEED,
                trainer=checksum(Path(__file__)),lock=checksum(LOCK),rank=8,alpha=16,
                optimizer="AdamW",lr=.0002,batch=1,adapter_format="peft-safetensors")


@contextmanager
def stage_step(out: Path,step: int) -> Iterator[Path]:
    """Only a complete step gets a resumable directory, on the same filesystem."""
    if shutil.disk_usage(out).free<512*2**20:
        raise OSError("disk margin")
    pending=out/f".step-{step}"
    pending.mkdir()
    try:
        yield pending
        files=("adapter.safetensors","optimizer.safetensors","checkpoint.json")
        if not all((pending/name).is_file() for name in files):
            raise ValueError("unfinished step")
        ready=out/f"step-{step}"
        ready.mkdir()
        pending.rename(ready/"checkpoint")
    except BaseException:
        for name in ("adapter.safetensors","optimizer.safetensors","checkpoint.json"):
            (pending/name).unlink(missing_ok=True)
        pending.rmdir()
        raise


def read_checkpoint(path: Path,expected: dict) -> dict:
    if not path.is_relative_to(Path("runs5").resolve()) or path.name!="checkpoint" or path.is_symlink():
        raise ValueError("invalid checkpoint path")
    meta=json.loads((path/"checkpoint.json").read_bytes())
    if (meta["identity"]!=expected or type(meta["step"]) is not int or type(meta["steps"]) is not int or
            not 1<=meta["step"]<=meta["steps"] or path.parent.name!=f"step-{meta['step']}" or
            not math.isfinite(meta["loss"]) or
            meta["adapter"]!=checksum(path/"adapter.safetensors") or
            meta["optimizer"]!=checksum(path/"optimizer.safetensors")):
        raise ValueError("wrong base, training data, or checkpoint")
    return meta


def check_budget(base: str,profile: str,limit: int,interval: int,minutes: int) -> None:
    if base=="8b" and profile=="rtx5060":
        raise PermissionError("8B GPU disabled on this PC")
    if not 1<=interval<=100 or not 1<=minutes<=60 or not 1<=limit<=1000:
        raise ValueError("invalid pilot budget")


def roundtrip(out: Path,profile: str,operation: str,source: Path|None,folder: Path|None,
              limit: int,task: str,base: str="0.5b",interval: int=10,minutes: int=30) -> None:
    from transformers import AutoTokenizer
    import torch
    from safetensors.torch import save_file,load_file
    from .approved57 import load_approved,valid_generation
    start=perf_counter()
    settings=PROFILES[profile]
    if settings.get("plan_only") and operation!="dry-run":
        raise ValueError("planning only")
    control=folder is None
    if control and operation not in ("dry-run","baseline"):
        raise ValueError("no training on controls")
    if operation in ("fit","resume") and (task=="all" or limit<1):
        raise ValueError("choose a single training task and a positive step limit")
    devices=settings["device"]
    cuda=devices=="cuda"
    check_budget(base,profile,limit,interval,minutes)
    if operation!="dry-run":
        guard(devices)
    token_path=base62.verified(base,weights=operation!="dry-run")
    from transformers import AutoConfig,AutoModelForCausalLM
    config=AutoConfig.from_pretrained(token_path,local_files_only=True,trust_remote_code=False)
    with torch.device("meta"):
        skeleton=AutoModelForCausalLM.from_config(config,trust_remote_code=False)
    parameter_count=sum(p.numel() for p in skeleton.parameters())
    if skeleton.__class__.__name__!=base62.REGISTRY[base]["architecture"]:
        raise ValueError("wrong architecture")
    del skeleton
    tok=AutoTokenizer.from_pretrained(token_path,local_files_only=True,trust_remote_code=False)
    if not tok.chat_template or tok.pad_token_id is None or tok.pad_token_id==tok.eos_token_id:
        raise ValueError("missing template or padding")
    if control:
        freeze="fixture-only"
        data={"train":[],"dev":CONTROLS}
    else:
        freeze,data=load_approved(folder)
    ident=dict(identity(profile,freeze,base),task=task,template=base62.metadata(base)["template_sha256"])
    prepared={}
    counts={}
    for split,lines in data.items():
        entries=[]
        for line in lines:
            if task!="all" and task!=line["task"]:
                continue
            ids,labels=encode(tok,line["messages"],settings["sequence"])
            entries.append((line["task"],line["genre"],ids,labels))
        prepared[split]=entries
        counts[split]=dict(rows=len(entries),tokens=sum(len(x) for _,_,x,_ in entries),
            labels=sum(v!=-100 for _,_,_,y in entries for v in y),truncated=0)
    train,dev=prepared["train"],prepared["dev"]
    if not dev or not control and not train:
        raise ValueError("missing independent split for task")
    accumulation=settings["accumulation"]
    steps=math.ceil(len(train)/accumulation)
    from .capacity62 import statistics
    for name,items in prepared.items():
        counts[name]["lengths"]=statistics([len(x) for _,_,x,_ in items])
    report=dict(identity=ident,fixture=control,counts=counts,steps_per_epoch=steps,
                parameters=parameter_count,weight_bytes=base62.metadata(base)["weights_bytes"],
                estimated_packed_weight_mib=round(parameter_count*(16 if base!="0.5b" and profile=="cpu" else settings["bits"])/8/2**20,1),
                overhead="excludes non-quantized layers, activations, optimizer and CUDA context")
    if operation=="dry-run":
        write(out/"result.json",report)
        return
    if operation=="baseline" and not control:
        raise ValueError("use compare for reviewed data")
    if source:
        meta=read_checkpoint(source,ident)
        if meta["steps"]!=steps:
            raise ValueError("step mismatch")
    elif operation not in ("baseline","fit"):
        raise ValueError("checkpoint required")
    if shutil.disk_usage(out).free<512*2**20:
        raise OSError("disk margin")
    if base!="0.5b" and profile=="cpu" and operation in ("fit","resume"):
        raise PermissionError("large models CPU inference only")
    if base!="0.5b" and profile=="cpu":
        from psutil import virtual_memory
        free_mib=virtual_memory().available/2**20
        if free_mib<9216 or shutil.disk_usage(out).free<parameter_count*2+4*2**30:
            raise MemoryError("insufficient headroom")
    torch.set_num_threads(1)
    torch.manual_seed(SEED)
    kwargs=dict(local_files_only=True,trust_remote_code=False,use_safetensors=True,attn_implementation="eager")
    if cuda:
        from transformers import BitsAndBytesConfig
        torch.cuda.set_per_process_memory_fraction(.40)
        kwargs.update(device_map={"":0},quantization_config=BitsAndBytesConfig(load_in_4bit=True,
                      bnb_4bit_quant_type="nf4",bnb_4bit_compute_dtype=torch.bfloat16))
    if not cuda and base!="0.5b":
        kwargs.update(torch_dtype=torch.bfloat16,low_cpu_mem_usage=True)
        # Accelerate hooks use the verified safetensors for disk-offloaded layers.
        if free_mib<parameter_count*2/2**20+5120:
            kwargs.update(device_map="auto",max_memory={"cpu":"3GiB"},offload_folder=str(out/"offload"),
                          offload_state_dict=True)
            report["offload"]="cpu+disk"
    model=AutoModelForCausalLM.from_pretrained(token_path,**kwargs)
    if not cuda and any(p.is_cuda for p in model.parameters()):
        raise RuntimeError("wrong device")
    model.config.use_cache=False
    samples=[]
    def sample() -> None:
        if cuda:
            samples.append(gpu_check())
        elif base!="0.5b" and virtual_memory().available<3*2**30:
            raise MemoryError("CPU margin")
    def resources() -> dict:
        return dict(seconds=perf_counter()-start,peak_cuda=torch.cuda.max_memory_allocated() if cuda else None,
                    max_temp_c=max((v["temp"] for v in samples),default=None),
                    min_free_mib=min((v["free"] for v in samples),default=None))
    def batch(row):
        return dict(input_ids=torch.tensor([row[2]],device=devices),labels=torch.tensor([row[3]],device=devices))
    def evaluate() -> dict:
        model.eval()
        groups=defaultdict(list)
        with torch.inference_mode():
            for row in dev:
                sample()
                result=model(**batch(row))
                value=float(result.loss)
                if not math.isfinite(value):
                    raise ValueError("nonfinite score")
                groups[(row[0],row[1])].append(value)
        return {task_name+" · "+genre:dict(count=len(v),loss=sum(v)/len(v)) for (task_name,genre),v in groups.items()}
    if operation=="baseline":
        report.update(base=evaluate(),**resources())
        write(out/"result.json",report)
        return
    from peft import (get_peft_model,LoraConfig,prepare_model_for_kbit_training,
                      get_peft_model_state_dict,set_peft_model_state_dict)
    if cuda:
        if not getattr(model,"is_loaded_in_4bit",False):
            raise RuntimeError("4 bit mode required")
        model=prepare_model_for_kbit_training(model,gradient_checkpointing_kwargs={"use_reentrant":False})
    model=get_peft_model(model,LoraConfig(task_type="CAUSAL_LM",target_modules=ident["modules"],
                         r=ident["rank"],lora_alpha=ident["alpha"],lora_dropout=0,bias="none"))
    params={n:p for n,p in model.named_parameters() if p.requires_grad}
    if not params or not all("lora_" in n for n in params):
        raise RuntimeError("unfrozen base")
    optimizer=torch.optim.AdamW(params.values(),lr=ident["lr"],foreach=False)
    step=0
    best=None
    if source:
        weights=load_file(source/"adapter.safetensors")
        set_peft_model_state_dict(model,weights)
        live=get_peft_model_state_dict(model,save_embedding_layers=False)
        if set(live)!=set(weights) or any(not torch.equal(t.cpu(),weights[n]) for n,t in live.items()):
            raise ValueError("adapter mismatch")
        state=load_file(source/"optimizer.safetensors")
        for name,p in params.items():
            optimizer.state[p]={k:state[name+"."+k].to("cpu" if k=="step" else devices)
                                for k in ("exp_avg","exp_avg_sq","step")}
        torch.set_rng_state(state["rng"])
        if cuda:
            torch.cuda.set_rng_state(state["cuda_rng"])
        step=meta["step"]
        best=meta.get("best")
    if operation in ("fit","resume"):
        if step>=steps:
            raise ValueError("already complete")
        model.train()
        stop_at=min(steps,step+limit)
        for _ in range(stop_at-step):
            if (out/"STOP").exists() or perf_counter()-start>=minutes*60:
                break
            sample()
            if not valid_generation(folder,freeze):
                raise PermissionError("withdrawn")
            # Linear decay is a pure function of the saved cursor.
            optimizer.param_groups[0]["lr"]=ident["lr"]*(steps-step)/steps
            optimizer.zero_grad(set_to_none=True)
            chunk=train[step*accumulation:(step+1)*accumulation]
            loss=0.
            for row in chunk:
                value=model(**batch(row)).loss/len(chunk)
                if not torch.isfinite(value):
                    raise ValueError("nonfinite training loss")
                value.backward()
                loss+=float(value.detach())
            torch.nn.utils.clip_grad_norm_(list(params.values()),1.,error_if_nonfinite=True)
            if not valid_generation(folder,freeze):
                raise PermissionError("withdrawn")
            optimizer.step()
            step+=1
            # A pause, final step or elapsed budget also triggers a durable checkpoint.
            if step%interval and step<stop_at and not (out/"STOP").exists() and perf_counter()-start<minutes*60:
                continue
            if load_approved(folder)[0]!=freeze:
                raise ValueError("withdrawn")
            scores=evaluate()
            model.train()
            score=sum(s["loss"]*s["count"] for s in scores.values())/len(dev)
            if not best or score<best["dev_loss"]:
                best=dict(dev_loss=score,step=step,run=out.name)
            with stage_step(out,step) as pending:
                save_file({k:v.detach().cpu().contiguous() for k,v in
                           get_peft_model_state_dict(model,save_embedding_layers=False).items()},pending/"adapter.safetensors")
                state={"rng":torch.get_rng_state()}
                if cuda:
                    state["cuda_rng"]=torch.cuda.get_rng_state()
                for name,p in params.items():
                    state.update({name+"."+k:v.cpu() for k,v in optimizer.state[p].items()})
                save_file(state,pending/"optimizer.safetensors")
                write(pending/"checkpoint.json",dict(identity=ident,step=step,steps=steps,loss=loss,resumed_from=meta["step"] if source else 0,best=best,dev_loss=score,
                    adapter=checksum(pending/"adapter.safetensors"),optimizer=checksum(pending/"optimizer.safetensors")))
                if load_approved(folder)[0]!=freeze:
                    raise PermissionError("withdrawn")
            read_checkpoint((out/f"step-{step}"/"checkpoint").resolve(),ident)
            print("checkpoint",step,flush=True)
        report.update(step=step,best=best,complete=step==steps,stopped=step<steps)
    else:
        with model.disable_adapter():
            report["base"]=evaluate()
        report["adapter"]=evaluate()
        with model.disable_adapter():
            if evaluate()!=report["base"]:
                raise RuntimeError("rollback mismatch")
        report.update(rollback=True,step=step,source=str(source.relative_to(Path.cwd())))
    if load_approved(folder)[0]!=freeze:
        raise ValueError("withdrawn")
    report.update(**resources())
    write(out/"result.json",report)


def main() -> None:
    parser=argparse.ArgumentParser()
    parser.add_argument("operation",choices=["dry-run","baseline","fit","resume","evaluate","compare","verify","rollback"])
    parser.add_argument("--profile",choices=list(PROFILES),default="cpu")
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--task",choices=["teaching","intent","review","all"],default="all")
    parser.add_argument("--limit",type=int,default=1,choices=range(1,1001))
    parser.add_argument("--base",choices=base62.REGISTRY,default="0.5b")
    parser.add_argument("--interval",type=int,default=10)
    parser.add_argument("--minutes",type=int,default=30)
    parser.add_argument("--source",type=Path)
    parser.add_argument("--folder",type=Path)
    args=parser.parse_args()
    if not args.out.resolve().is_relative_to(Path("runs5").resolve()):
        raise ValueError("only local reports")
    if args.operation=="fit" and args.source:
        raise ValueError("use resume")
    try:
        roundtrip(args.out,args.profile,args.operation,args.source.resolve() if args.source else None,
                  args.folder,args.limit,args.task,args.base,args.interval,args.minutes)
    except (Exception,KeyboardInterrupt) as exc:
        # Keep prompts, private files and tensor values out of the parent log.
        write(args.out/"failure.json",dict(error=type(exc).__name__,operation=args.operation))
        raise SystemExit(1) from None


if __name__=="__main__":
    main()
