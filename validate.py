# comic-to-jsonl/validate.py — 需先安裝: pip install jsonschema
import json
import re
import sys
from pathlib import Path
from jsonschema import Draft202012Validator

SCHEMA_PATH = Path("references/schema.json")
CONFIG_PATH = Path("project_config.json")


def has_blur_marker(obj: dict) -> bool:
    """遍歷除 image_quality_note 外的文字欄位，檢查是否包含 [模糊 標記。"""
    if "[模糊" in (obj.get("page_layout_note") or ""):
        return True
    if any("[模糊" in note for note in obj.get("cross_panel_notes", [])):
        return True
    for panel in obj.get("panels", []):
        if "[模糊" in (panel.get("visual_description") or ""):
            return True
        for elem in panel.get("text_elements", []):
            if "[模糊" in (elem.get("text") or ""):
                return True
    return False


def validate_file(target_path: Path) -> int:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)

    enable_text_zh = None
    if CONFIG_PATH.exists():
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        enable_text_zh = config.get("enable_text_zh")

    errors = 0
    pages = []

    with target_path.open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                print(f"[Line {line_no}] JSON 解析失敗: {e}")
                errors += 1
                continue

            page = obj.get("page")

            # 1. Schema 驗證 (含 minItems, minLength, uniqueItems, allOf/if-then)
            for err in validator.iter_errors(obj):
                path_str = "/".join(map(str, err.path))
                print(f"[Line {line_no} | page={page}] Schema 錯誤 ({path_str}): {err.message}")
                errors += 1

            # 2. page_id 尾碼與 page 一致性
            m = re.search(r"_p(\d{3,})$", obj.get("page_id", ""))
            if not m or int(m.group(1)) != page:
                print(f"[Line {line_no}] page_id ({obj.get('page_id')}) 與 page ({page}) 不一致")
                errors += 1

            # 3. panel_index 連續性 (1..N)
            indices = [p.get("panel_index") for p in obj.get("panels", [])]
            if indices != list(range(1, len(indices) + 1)):
                print(f"[Line {line_no} | page={page}] panel_index 不連續: {indices}")
                errors += 1

            # 4. [模糊 標記與 image_quality_note 連動
            if has_blur_marker(obj) and obj.get("image_quality_note") is None:
                print(f"[Line {line_no} | page={page}] 含 [模糊 標記，但 image_quality_note 為 null")
                errors += 1

            # 5. enable_text_zh 開關一致性 (僅在讀取到 project_config.json 時檢查)
            if enable_text_zh is not None:
                for p_idx, panel in enumerate(obj.get("panels", []), start=1):
                    for t_idx, elem in enumerate(panel.get("text_elements", []), start=1):
                        has_key = "text_zh" in elem
                        if enable_text_zh and not has_key:
                            print(f"[Line {line_no} | page={page}] panel {p_idx} text {t_idx} 缺少 text_zh（config 已啟用）")
                            errors += 1
                        elif not enable_text_zh and has_key:
                            print(f"[Line {line_no} | page={page}] panel {p_idx} text {t_idx} 不應輸出 text_zh（config 未啟用）")
                            errors += 1

            pages.append(page)

    # 6. 重複頁碼檢查
    if len(pages) != len(set(pages)):
        print("[全域] 發現重複頁碼！")
        errors += 1

    print(f"\n驗證完成：共 {len(pages)} 頁，發現 {errors} 個錯誤。")
    return 1 if errors > 0 else 0


def main() -> None:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("final.jsonl")
    sys.exit(validate_file(target))


if __name__ == "__main__":
    main()