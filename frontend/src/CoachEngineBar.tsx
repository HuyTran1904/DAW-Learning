export type OllamaModel =
  | "qwen2.5:0.5b"
  | "qwen3:4b-instruct-2507-q4_K_M"
  | "qwen3:8b-q4_K_M";

export type InferenceDevice = "auto" | "cpu";

export function CoachEngineBar({
  teacher,
  local,
  rerank,
  model,
  device,
  onToggleLocal,
  onToggleRerank,
  onChangeModel,
  onChangeDevice,
  onApplyPreset40,
}: {
  teacher: boolean;
  local: boolean;
  rerank: boolean;
  model: OllamaModel;
  device: InferenceDevice;
  onToggleLocal: (checked: boolean) => void;
  onToggleRerank: (checked: boolean) => void;
  onChangeModel: (model: OllamaModel) => void;
  onChangeDevice: (device: InferenceDevice) => void;
  onApplyPreset40: () => void;
}) {
  return (
    <div className="coachEngineStrip">
      <div className="engineStripRow">
        <span className="engineStripLabel" aria-hidden="true">
          ENGINE
        </span>
        <label className={"engineTogglePill" + (local ? " isOn" : "")}>
          <input
            type="checkbox"
            disabled={teacher}
            checked={local}
            onChange={(e) => onToggleLocal(e.target.checked)}
          />
          <span>Dùng Ollama trên máy</span>
        </label>
        <label className={"engineTogglePill" + (rerank ? " isOn" : "")}>
          <input
            type="checkbox"
            checked={rerank}
            onChange={(e) => onToggleRerank(e.target.checked)}
          />
          <span>Thử xếp hạng MiniLM</span>
        </label>
      </div>

      {local && (
        <div className="engineLocalConfig">
          <label className="microField">
            Mô hình
            <select
              value={model}
              onChange={(e) => onChangeModel(e.target.value as OllamaModel)}
            >
              <option>qwen2.5:0.5b</option>
              <option>qwen3:4b-instruct-2507-q4_K_M</option>
              <option>qwen3:8b-q4_K_M</option>
            </select>
          </label>
          <label className="microField">
            Thiết bị
            <select
              value={device}
              onChange={(e) =>
                onChangeDevice(e.target.value as InferenceDevice)
              }
            >
              <option value="auto">Tự động · GPU nếu có</option>
              <option value="cpu">Chỉ CPU</option>
            </select>
          </label>
          <button
            type="button"
            className="enginePresetBtn"
            onClick={onApplyPreset40}
          >
            Cấu hình 4.0
          </button>
          {device === "auto" && model.startsWith("qwen3:8b") && (
            <div className="modelWarning" role="status">
              <p>
                8B cần nhiều bộ nhớ GPU. Nếu màn hình từng chớp đen, hãy chọn
                CPU. Phản hồi sẽ chậm hơn.
              </p>
              <button type="button" onClick={() => onChangeDevice("cpu")}>
                Dùng 8B trên CPU
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
