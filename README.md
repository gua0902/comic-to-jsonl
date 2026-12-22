# comic-to-jsonl

將漫畫單頁圖檔轉譯為**最小資訊缺損、客觀且可驗證**的 JSONL 文字鏡像（Lossless Textual Proxy），適用於劇情檢索、統計分析與後續文本處理。

## 核心特色

* **客觀場記原則**：只記錄畫面可見的物理事實，禁止心理腦補、文學潤飾與假精確距離。
* **無狀態星狀工作流**：萃取階段的 Subagent 彼此隔離、不傳遞歷史結果，避免跨頁幻覺；僅主控端負責跨頁整合與角色統一。
* **原文無損**：`text` 欄位完整保留原文、標點與異體字；無法辨識處統一標記 `[模糊]` 或 `[模糊:部分內容]`，並強制連動 `image_quality_note`。
* **雙語選配**：透過 `project_config.json` 的 `enable_text_zh` 開關控制是否獨立輸出中文譯文欄位 `text_zh`，不覆蓋原文。
* **離線自動化品管**：附帶 `validate.py` 逐行驗證 JSONL、JSON Schema（Draft 2020-12）、頁碼對應、分鏡連續性與 `[模糊]` 連動規則。

## 專案結構

```text
comic-to-jsonl/
├── SKILL.md                  # 核心工作流與萃取規則
├── validate.py               # 本地逐行 JSONL 驗證腳本
├── references/
│   ├── schema.json           # 本地離線驗證用 JSON Schema (Draft 2020-12)
│   ├── characters.json       # 主要角色 ID 與純視覺特徵表（開新專案時填寫）
│   └── examples.md           # 正例、反例與邊界案例範例集
└── README.md
```

實際執行專案時，會於根目錄另外產生：
* `project_config.json`（專案設定：圖檔路徑、總頁數、閱讀順序、批次大小、`enable_text_zh` 開關等）
* `temp/batch_001.jsonl` 與 `temp/errors/batch_001.error.jsonl`（批次暫存與獨立錯誤紀錄）
* `final.jsonl`（最終合併資料集）及選填的 `final.missing_pages.json`

## 三階段工作流

1. **預備與初始化**：建立 `project_config.json` 與 `references/characters.json`，確認閱讀順序、批次大小與預估呼叫次數。
2. **無狀態星狀萃取**：以 3–5 頁為一批次派發獨立 Subagent 處理，寫入 `temp/batch_XXX.jsonl`，支援斷點續傳與失敗重試。
3. **驗證與互動確認**：執行 `validate.py` 檢查格式與邏輯約束，進行差異化硬事實驗證（2–3 輪正規化多數決），由主控端列出修改點清單供使用者確認後輸出 `final.jsonl`。

## 快速開始

### 1. 安裝驗證依賴

```bash
pip install jsonschema
```

### 2. 建立專案設定（於 `comic-to-jsonl/` 根目錄新增 `project_config.json`）

```json
{
  "image_dir": "pages/",
  "total_pages": 10,
  "page_id_prefix": "v01",
  "genre": "日常",
  "reading_order": "left_to_right, top_to_bottom",
  "has_double_spread": false,
  "batch_size": 5,
  "enable_text_zh": false,
  "max_verify_rounds": 3
}
```

### 3. 填入主要角色

編輯 `references/characters.json`，僅填寫純視覺特徵（髮型、髮色、服裝、配件等）：

```json
{
  "characters": [
    {
      "id": "char_a",
      "name": "主角名稱",
      "aliases": [],
      "visual_traits": "黑短髮、深色長外套"
    }
  ]
}
```

### 4. 執行驗證腳本

```bash
cd comic-to-jsonl
python validate.py temp/batch_001.jsonl
# 或驗證最終輸出
python validate.py final.jsonl
```

驗證通過回傳退出碼 `0`；有錯誤則列出對應行號、頁碼與原因，並回傳退出碼 `1`。

## 注意事項

* **Schema API 相容性**：`references/schema.json` 內含 `allOf`/`if-then` 條件約束與 `uniqueItems`，供**本地離線驗證器**使用。請勿未經改寫直接傳入不支援該 JSON Schema 子集的 API `response_schema` 參數。
