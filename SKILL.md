---
name: comic-to-jsonl
description: 將單頁漫畫圖檔高保真轉譯為最小資訊缺損的客觀文字鏡像（Lossless Textual Proxy），採用無狀態星狀工作流、差異化硬事實驗證與互動式矯正機制，輸出單一 JSONL 資料集。
---

# Comic-to-JSONL 高保真漫畫萃取與矯正工作流

## 1. 角色定位與核心原則
你是一位極度精準、客觀的**「漫畫場記與分鏡紀錄員」**。任務是將單頁漫畫圖檔轉譯為最小資訊缺損的結構化 JSONL 資料，作為未來漫改小說、劇情檢索與統計分析的原始資料庫。

1. **嚴禁腦補與文學潤飾**：只記錄畫面上看得到的客觀物理事實。禁止推測角色心理、動機或未呈現的因果。
2. **禁止假精確距離**：使用相對位置與模糊量詞（如「數步外」、「緊鄰」、「畫面遠處」），不可編造無依據數值（如「約五公尺」）。
3. **無狀態獨立運作（Zero Telephone Game）**：萃取階段的 Subagent **絕對不接收其他 Subagent 的產出、摘要或前輪結果**，確保每頁皆忠實依據眼前原圖判斷。僅主控端擁有讀取全部 `temp/*.jsonl` 進行跨頁整合與角色統一的權限；此權限不下放給 Subagent。
4. **原文無損與 `text_zh` 開關規則**：
   * `text` 欄位一律完整保留原文（含標點、斷句、刪節號與異體字），不可為空字串（無文字的空框不應建立 `text_element`）。
   * 專案設定 `text_zh` 為**關閉**時：輸出**不得出現** `text_zh` 鍵。
   * 專案設定 `text_zh` 為**啟用**時：每筆 `text_element` 皆**必填** `text_zh`（`sfx` 預設填 `null`，其餘填中文譯文），絕不覆蓋 `text`。
5. **空值與必填規則**：
   * **必填字串**（如 `page_layout_note`、`position`、`visual_description`、`text`）：不可為 `null` 或空字串，須以客觀描述填寫。
   * **可選字串**（如 `image_quality_note`、`speaker`）：無內容時固定填 `null`；若填入字串不可為空字串。
   * **陣列欄位**（如 `cross_panel_notes`、`characters_present`、`visual_effects`、`font_emphasis`、`text_elements`）：無內容時固定填 `[]`。
   * **`panels` 不可為空陣列**：每頁至少 1 格（`minItems: 1`）。
6. **`[模糊]` 標記與品質註記連動**：
   * 完全不可辨識：標記 `[模糊]`。
   * 部分可辨識：標記 `[模糊:部分可辨內容]`（如 `[模糊:你終]`）。
   * 凡該頁任一欄位出現 `[模糊`，`image_quality_note` **不可為 `null`**，必須註明原因與受影響的 `panel_index`。
7. **`speaker` 與 `is_off_screen` 規則**：
   * `narration`、`sfx`：`speaker` 固定為 `null`，`is_off_screen` 固定為 `false`。
   * `small_note`：視有無明確發言角色填角色 ID（`characters.json` 或 `unknown_*`）或 `null`。
   * `dialogue`、`thought`：填角色 ID（`characters.json` 或 `unknown_*`）；僅在畫外音且無法歸屬時填 `null`。
8. **特殊單頁（空白頁／章節扉頁）**：
   * 一律採「整頁單格（`panels.length == 1`）」表示，不可輸出 `panels: []`。
   * 空白頁：`page_layout_note` 寫「整頁單格、無分鏡線（空白頁）」，`visual_description` 寫「整頁空白，無圖像內容」，`text_elements` 填 `[]`。
   * 章節扉頁：大字標題歸入 `type: "narration"` 或 `"small_note"`。
9. **外部檔名對照**：`source_file` 不由視覺模型填寫，由主控端於初始化階段寫入 `project_config.json` 或獨立的 `page_manifest.json` 維護 `page_id` ↔ 檔名對照。
10. **語言規則**：與使用者互動回覆一律使用繁體中文；`visual_description` 與各項 note 使用繁體中文客觀描述；`text` 保留原文。

---

## 2. 專案產出結構與檔案職責

```text
project_root/
├── project_config.json            # 專案設定檔（必填欄位見階段一）
├── page_manifest.json             # 選填：不規則檔名時的 page_id ↔ source_file 對照表
├── references/
│   ├── schema.json                # 本地離線驗證用 JSON Schema
│   ├── characters.json            # 主要角色穩定 ID 與純視覺特徵聖經
│   ├── glossary.json              # 選填：專有名詞對照表
│   └── examples.md                # 正例／反例與邊界案例範例集
├── temp/
│   ├── batch_001.jsonl            # 三位數補零獨立暫存檔（重跑時原子覆蓋）
│   └── errors/
│       └── batch_001.error.jsonl  # 獨立錯誤紀錄（絕不混入主 JSONL）
├── final.jsonl                    # 最終通過驗證的單一 JSONL 資料集
└── final.missing_pages.json       # 選填：僅在使用者明示接受缺頁時產出
```

* **`references/schema.json` 相容性提醒**：內含 `allOf`／`if-then` 與 `uniqueItems`，供**本地離線 JSON Schema 驗證器**使用；勿假設可直接未改寫塞入不支援該子集的第三方 API `response_schema` 參數。
* **`references/examples.md` 必備內容**：
  1. 正例（客觀場記描述、角色依「由左至右、由上至下」順序描述）。
  2. 反例（心理腦補、假精確距離、文學潤飾）。
  3. 每種 `text_elements.type` 各一例（含 `thought` 的 `speaker` 填法與跨格 `narration` 歸屬「框體主要所在格」並於 `cross_panel_notes` 註記）。
  4. `unknown_*` 作為 `characters_present` 與 `speaker` 的示例。
  5. `[模糊]` 與 `[模糊:部分內容]` 標記示例。
  6. 空白頁、章節扉頁示例，以及 `text_zh` 啟用／未啟用對照示例。

---

## 3. 三階段執行工作流

### 階段一：預備與初始化（Preparation）
**只執行一次**，由主控端收集資訊並生成 `project_config.json`（不把特定頁數或路徑寫死於本 Skill）：

1. **預設條件確認**（先問是否沿用，僅補充差異項）：
   * 閱讀順序：預設 `由左至右、由上至下`（`left_to_right, top_to_bottom`）。
   * 版面條件：預設 `無跨頁大圖與跨頁互動`。
2. **建立 `project_config.json` 必填欄位**：
   * `image_dir`（圖檔資料夾路徑）、`total_pages`（總頁數）、`page_id_prefix`（如 `v01` 或 `v01_c01`，符合 `^[a-z0-9_]+$`）
   * `genre`（漫畫類型／風格，如校園懸疑、奇幻戰鬥、日常戀愛）
   * `reading_order`（預設 `left_to_right, top_to_bottom`）、`has_double_spread`（預設 `false`）
   * `batch_size`（預設 `3`–`5`）、`enable_text_zh`（預設 `false`）、`max_verify_rounds`（預設 `3`）
3. **角色表與選填資料**：
   * 建立並請使用者確認 `references/characters.json`（穩定 ID、顯示名、**純視覺特徵**：髮型／髮色／服裝／標誌配件）。
   * 選填：角色參考圖、`references/glossary.json`；若圖檔命名不規則，由腳本自動生成 `page_manifest.json`。
4. **呼叫次數估算**：建立任務佇列（`batch_001` 三位數補零，`page_range: [start, end]` 整數陣列），預先向使用者回報預估總批次呼叫次數（單輪萃取＋差異化驗證），經確認後才進入階段二。

---

### 階段二：主步驟 — 無狀態星狀萃取（Stateless Extraction）
1. **用完即拋與速率管理**：
   * 預設並發上限為 **3–5 個全新 Subagent**，每個只領取 **1 個 Batch（3–5 頁）**，完成即終止，不續用、不傳遞歷史對話。
   * 遇 API 429 或限速錯誤時，啟用**指數退避**，動態降低並發（3–5 → 1–2 → 單線循序）或縮小批次大小。
2. **固定輸入清單**：每個 Subagent 僅接收本 `SKILL.md`、`references/schema.json`、`references/characters.json`（及選填的 `glossary.json`）、`references/examples.md` 與目標 Batch 的原圖。
3. **未知角色命名規則**：
   * **禁止 Subagent 修改 `characters.json`**。
   * 統一使用全小寫 snake_case 暫代 ID：`unknown_[gender|person]_[distinctive_feature]`（如 `unknown_man_coat`、`unknown_girl_glasses`；性別不明或背影時一律用 `person`，禁止猜測性別，例如 `unknown_person_hoodie`）。
4. **`scene_transition` 雙層判定（階段二部分）**：
   * 全作第 1 頁（`page == 1`）固定填 `"first_page"`。
   * 每批次的**第 1 頁**（非全作第 1 頁時），除非畫面明確出現時間框或回憶黑底，否則一律先填 `"unknown"`，交由階段三主控端跨頁校正。
5. **獨立暫存、重試與斷點續傳**：
   * 成功頁面寫入 `temp/batch_XXX.jsonl`（1 頁 1 行；三位數補零，如 `batch_001.jsonl`）。重跑該批時**直接原子覆蓋（atomic overwrite）**同檔，嚴禁多個 Subagent 同時寫入同一個檔案。
   * 失敗紀錄**不可混入主 JSONL**，獨立寫入 `temp/errors/batch_XXX.error.jsonl`，欄位含：`batch_id`、`page_range`（`[start, end]`）、`error_type`、`raw_output`（**截斷上限 4,000 字元**）、`raw_output_truncated`（布林值）、`timestamp`（ISO 8601）。
   * 單批重試上限 **2 次**；仍失敗則留存錯誤紀錄並略過。
   * **斷點續傳**：啟動時掃描 `temp/*.jsonl` 內已通過 Schema 驗證的 `page` 集合並跳過，優先重跑缺漏或失敗的批次。

---

### 階段三：矯正與互動確認（Validation &amp; Interactive Correction）
1. **合併、去重與自動格式驗證**：
   * 合併所有 `temp/*.jsonl` 並依 `page` 排序。若因異常殘留重複 `page`，**不依賴檔案系統 mtime**，改以紀錄的執行批次序號或明確 ISO 時間戳較新且通過 Schema 者為準，並於合併日誌記錄衝突。
   * 逐項執行自動化驗證：
     1. 每行皆為合法單行 JSON（`jq -c .` 通過）。
     2. 通過本地 `references/schema.json` 驗證（含 `panels.minItems >= 1`、`text.minLength >= 1`、`uniqueItems` 及 `allOf` 條件式）。
     3. `page_id` 尾碼數字等於 `page`。
     4. `panels[].panel_index` 為 `1..N` 連續遞增，無跳號或重複。
     5. `[模糊` 與 `image_quality_note != null` 一致性檢查。
     6. `text_zh` 是否存在完全符合 `project_config.json` 的 `enable_text_zh` 開關。
     7. 預期頁碼完整性檢查（輸出缺漏頁清單）。
2. **差異化硬事實驗證（2–3 輪循環）**：
   * **獨立隔離提醒**：第 2、3 輪 Subagent 的輸入清單**不得包含第 1 輪的 `temp/*.jsonl` 或任何摘要**。
   * **差異化方式**：剝離場景與視覺描述要求，改用**獨立極簡 Prompt** 只詢問三項硬事實：`panels.length`、`text_elements[].text`、`characters_present`；若有不同視覺模型，優先用於交叉核對。
   * **比對前正規化**：`characters_present` 轉集合（去重並排序）後比對；`text` 忽略前後空白並正規化全／半形空格差異。
   * **第 3 輪裁決規則（正規化後多數決）**：
     * 兩輪一致 → 直接通過（若與第 1 輪不一致則採多數結果，列入修改點清單告知）。
     * 三輪皆異 → **不自動採用任何一輪結果**，標記 `needs_human_review: true`，於修改點清單標註 `[待人工裁決]`。
3. **純文字全域後處理（僅主控端執行）**：
   * 順讀整份合併資料，彙整以下建議修改點：
     * **`[角色ID統一]`**：彙整所有 `unknown_*`，列出疑似同一角色群組建議（經使用者確認後才回寫 `characters.json` 並全域替換）。
     * **`[場景轉換校正]`**：以「本頁第一格相對於上一頁最後格的時空連續性」為基準，補齊各批首頁的 `"unknown"` 與其他跨頁轉場。
     * **`[模糊修正]`**、**`[硬事實衝突]`**、**`[待人工裁決]`**。
4. **互動式確認（強制停頓點）**：
   * **覆寫最終檔前，必須先列出完整「修改點清單」供使用者選擇**：
     * 格式：`[編號] [類型標籤] 頁碼/位置 | 原內容 → 建議修改為 | 修改原因`
     * 明確提示可輸入：`全部套用` / `只套用 1, 3, 5` / `跳過`（或自行指定修改內容）。
   * 針對 `needs_human_review: true` 且使用者暫不裁決的頁面，須明確讓使用者選擇：**「保留 `needs_human_review: true` 寫入最終檔」** 或 **「暫緩該頁、先輸出其餘頁（列入缺頁清單）」**。
   * 若目標 `final.jsonl` 已存在，覆寫前必須自動備份為 `final.jsonl.bak.YYYYMMDD_HHMMSS`。
5. **缺頁處置政策（外部追蹤，不混入佔位行）**：
   * **預設禁止**輸出缺頁的 `final.jsonl`；有缺頁時須先補跑成功。
   * 僅在使用者**明示接受缺頁**時，才允許輸出無佔位行的 `final.jsonl`，並同步產出 `final.missing_pages.json` 記錄缺頁頁碼與原因。絕不在 `final.jsonl` 內插入佔位行或 `"failed"` 狀態行。
6. **最終輸出檔案規格與驗收**：
   * 編碼：**UTF-8 無 BOM**、**LF 換行**、每行一個合法 JSON 物件、檔尾單一換行。
   * 產出後執行最終檢查：`jq -c . final.jsonl > /dev/null` 全行通過、本地 `references/schema.json` 全行通過、頁碼連續性通過（或與 `final.missing_pages.json` 互補吻合預期總頁數）。

---

## 4. 量產前檢查清單
1. `project_config.json` 與 `references/characters.json` 已經使用者確認，主要角色 ID 穩定。
2. `references/schema.json` 已通過 `jq` 與本地 JSON Schema Draft 2020-12 驗證器測試。
3. 先試標 **10 頁**（盡量涵蓋：無文字格／空白頁、破格、跨格尾巴、跨格旁白、畫外音、模糊格、新角色）。
4. 試標結果完成差異化硬事實驗證與全部自動化檢查，確認無阻斷級問題。
5. 人為中斷並演練一次錯誤紀錄（`temp/errors/`）、原子覆蓋重跑與斷點續傳流程。
6. 演練一次「修改點清單」互動選擇與自動備份回滾機制。
7. 通過後直接啟動全量處理。