# Comic-to-JSONL 範例集 (`references/examples.md`)

## 1. 正例 vs. 反例

角色描述一律依「由左至右、由上至下」順序記錄。

| 項目 | 反例（禁止） | 正例（允許） |
| :--- | :--- | :--- |
| 心理腦補 | `char_a 感到十分無奈與憤怒。` | `char_a 眉頭內聚，嘴角單側上揚，視線垂向地面。` |
| 假精確距離 | `char_b 站在門外約兩公尺處。` | `char_b 位於畫面右側遠處，與左側 char_a 相隔數步。` |
| 文學潤飾 | `冰冷的雨滴讓空氣一片死寂。` | `窗玻璃布滿密集斜向白線，背景網點偏黑。` |
| 動作腦補動機 | `char_b 身體前傾，準備逃跑。` | `char_b 軀幹向右旋轉，左腳離地，右手抬至門把上方。` |
| 猜測性別 | `毛玻璃後站著陌生男子（unknown_man_frost）。` | `毛玻璃後有一道模糊人形剪影（unknown_person_frost）。` |

---

## 2. 綜合分鏡頁（涵蓋全部 `type`、`unknown_*`、畫外音、跨格旁白與破格）

前提：`enable_text_zh: false`（不得出現 `text_zh` 鍵）。

```json
{"schema_version":"1.0","page_id":"v01_p001","page":1,"page_layout_note":"由上至下共3列、合計4格；首列與底列橫跨整頁，中列均分左右兩格。背景網點偏暗，格間留白極窄。","scene_transition":"first_page","cross_panel_notes":["第1格旁白框壓過下緣格線延伸至第2格上方，歸入框體主要所在的第1格。","第3格角色指尖壓住並突出左側格線，形成頁內破格。"],"image_quality_note":null,"panels":[{"panel_index":1,"position":"左上（橫跨整列）","shot_size":"wide","camera_angle":"eye_level","characters_present":["char_a","unknown_person_hoodie"],"visual_effects":["網點變暗"],"visual_description":"狹長走廊遠景，盡頭為毛玻璃門。左側 char_a（黑短髮、深色長外套）背對鏡頭，右肩貼牆；右側門後透出一道模糊人形剪影（unknown_person_hoodie），五官與身形輪廓皆被霧面遮蔽。","text_elements":[{"type":"narration","container_style":"black_rect_white_text","font_emphasis":[],"speaker":null,"is_off_screen":false,"text":"走廊盡頭沒有開燈。"},{"type":"sfx","container_style":"no_border","font_emphasis":["large","bold"],"speaker":null,"is_off_screen":false,"text":"叩、叩。"}]},{"panel_index":2,"position":"中左","shot_size":"close_up","camera_angle":"eye_level","characters_present":["char_a"],"visual_effects":[],"visual_description":"char_a 側臉特寫，瞳孔縮小，嘴唇緊抿，太陽穴有一滴汗珠，視線朝向畫面右側畫外。左上角排有手寫小字。","text_elements":[{"type":"thought","container_style":"thought","font_emphasis":["small"],"speaker":"char_a","is_off_screen":false,"text":"門後的人是誰？"},{"type":"small_note","container_style":"no_border","font_emphasis":["tiny","handwritten"],"speaker":"char_a","is_off_screen":false,"text":"鎖好像沒扣緊。"}]},{"panel_index":3,"position":"中右","shot_size":"medium","camera_angle":"dutch_angle","characters_present":["unknown_person_hoodie"],"visual_effects":["集中線"],"visual_description":"門後中景傾斜構圖。unknown_person_hoodie 抬起右手，指尖壓住左側邊框向外突出，面部仍被遮蔽。","text_elements":[{"type":"dialogue","container_style":"dashed","font_emphasis":["tiny","shaky"],"speaker":"unknown_person_hoodie","is_off_screen":false,"text":"……門縫底下有東西。"},{"type":"dialogue","container_style":"shout","font_emphasis":["bold"],"speaker":null,"is_off_screen":true,"text":"喂，別去碰它！"}]},{"panel_index":4,"position":"底列（橫跨整列）","shot_size":"extreme_close_up","camera_angle":"high_angle","characters_present":[],"visual_effects":["背景留白"],"visual_description":"地面俯拍大特寫，門底縫隙露出一截白紙條，紙面中央印有黑色符號與數字。","text_elements":[{"type":"unknown","container_style":"unknown","font_emphasis":["handwritten"],"speaker":null,"is_off_screen":false,"text":"△—04"}]}]}
```

---

## 3. 邊界案例

### 3.1 `[模糊]` 與 `[模糊:部分內容]`
任一欄位出現 `[模糊` 時，`image_quality_note` 不可為 `null`，須註明原因與受影響 `panel_index`。

```json
{"schema_version":"1.0","page_id":"v01_p012","page":12,"page_layout_note":"整頁單格、無分鏡線，右側邊緣有大片灰階陰影。","scene_transition":"same_scene","cross_panel_notes":[],"image_quality_note":"第1格右上方對白框受反光覆蓋導致單字模糊；左側門板手寫小字過小且油墨暈開，完全不可辨識。","panels":[{"panel_index":1,"position":"整頁單格","shot_size":"medium_close","camera_angle":"eye_level","characters_present":["char_a"],"visual_effects":[],"visual_description":"左側門板貼有白色矩形紙條；char_a 站在門框右側面向鏡頭，雙手交疊於胸前。","text_elements":[{"type":"dialogue","container_style":"round","font_emphasis":["tiny"],"speaker":"char_a","is_off_screen":false,"text":"我從來沒有[模糊:見]過那個人。"},{"type":"small_note","container_style":"no_border","font_emphasis":["handwritten","tiny"],"speaker":null,"is_off_screen":false,"text":"[模糊]"}]}]}
```

### 3.2 空白頁
```json
{"schema_version":"1.0","page_id":"v01_p013","page":13,"page_layout_note":"整頁單格、無分鏡線（空白頁）","scene_transition":"unknown","cross_panel_notes":[],"image_quality_note":null,"panels":[{"panel_index":1,"position":"整頁單格","shot_size":"unknown","camera_angle":"unknown","characters_present":[],"visual_effects":[],"visual_description":"整頁空白，無圖像內容","text_elements":[]}]}
```

### 3.3 章節扉頁
```json
{"schema_version":"1.0","page_id":"v01_p014","page":14,"page_layout_note":"整頁單格、無分鏡線（章節扉頁），右側為大面積留白。","scene_transition":"time_skip","cross_panel_notes":[],"image_quality_note":null,"panels":[{"panel_index":1,"position":"整頁單格","shot_size":"full","camera_angle":"eye_level","characters_present":["char_a"],"visual_effects":["背景留白"],"visual_description":"char_a 站立於畫面中央偏左，雙手自然垂放，目視前方。右上角排印大型黑體直排標題文字。","text_elements":[{"type":"narration","container_style":"no_border","font_emphasis":["large","bold"],"speaker":null,"is_off_screen":false,"text":"第 2 話：走廊盡頭"}]}]}
```

---

## 4. `text_zh` 開關對照

* **`enable_text_zh: false`**（不得輸出 `text_zh` 鍵）：
```json
{"type":"dialogue","container_style":"round","font_emphasis":[],"speaker":"char_a","is_off_screen":false,"text":"……結構です。"}
```

* **`enable_text_zh: true`**（每筆必填 `text_zh`，`sfx` 預設 `null`，不覆蓋 `text`）：
```json
{"type":"dialogue","container_style":"round","font_emphasis":[],"speaker":"char_a","is_off_screen":false,"text":"……結構です。","text_zh":"……不用了。"}
{"type":"sfx","container_style":"no_border","font_emphasis":["large"],"speaker":null,"is_off_screen":false,"text":"シーン","text_zh":null}
```