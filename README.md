# Get FB ads and choose TOP-10

## How to run code
1) Docker run
```bash
make run
```

2) Python run 


 - Create venv
```bash
python -m venv .venv
```
 - Activate venv(Linux)
```bash
source .venv/bin/activate
```

- Install requirements
```bash
pip install -r requirements.txt
```
- Run code
```bash
python src/main.py
```

## Help command
1) Format run
```bash
make format
```

2) Mypy run
```bash
make mypy
```

### Code work
1) <b>Extract (optional)</b>

If `NEED_EXTRACT == True` →
- FBAdsConnector is called to:
  - query the Facebook Ad Library API
  - retrieve raw JSON
  - save it into PATH_DIR_RAW_DATA
  - return (`path_to_file`, `filename`)

- If `NEED_EXTRACT == False` - the local file PATH_FILE_EXTRACTED_RAW_DATA is used instead.

2) <b>Transform</b>
 - Uses FbAdTransformer to normalize → pandas.DataFrame
  - Takes the raw JSON file path 
  - Saves the normalized data as CSV into `PATH_DIR_CSV_NORM_DATA`
  - 
3) Score + Rank

CalculatorFbAdScore
- Adds individual scoring columns:
<br><br>
  1) language score — audience reach & clarity<br>
  <b>Why:</b> english and other widely used languages tend to yield broader reach and more stable engagement in mixed datasets.<br>
  <b>How:</b> simple mapping, prioritizing languages with larger potential audience.<br>
  <i>language_score:</i><br>
        1.0  if language == "en"<br>
        0.8  if language == "es"<br>
        0.5  if language == "fr"<br>
        0.0  otherwise
<br><br>
   2) cnt platform score — distribution breadth<br>
   <b>Why:</b> ads published across more platforms typically receive more impressions/coverage.<br>
   <b>How:</b> normalize the count of platforms by the maximum considered to keep the metric in [0, 1].<br>
   cnt_platform_score = min(len(publisher_platforms)/MAX_CNT_PLATFORM_FB_AD, 1)
<br><br>
   3) body len score — readability & message density<br>
   <b>Why:</b> extremely short texts lack substance; overly long ones reduce readability. We assume an optimal length near 150 chars.<br>
   <b>How:</b> piecewise triangular function with peak at best = 150, then a linear penalty up to max_len = 1000.<br>
    if body_len <= 0 then body_len_score = 0<br>
    elif body_len <= best then body_len_score = body_len / best<br>
    else then body_len_score = 1 - (body_len - best) / (max_len - best)
<br><br>
    4) media type score — format impact<br>
    <b>Why:</b> Video generally outperforms static images in attention; images outperform text-only.<br>
    <b>How:</b> discrete mapping by the dominant media type.<br>
    <i>media_type_score:</i><br>
    1.0   if media_type indicates - video<br>
    0.5   if media_type indicates  - image<br>
    0.0   otherwise<br>
<br><br>
    5) duration score — sustained performance signal<br>
    <b>Why:</b> Ads that survive at least a week are more likely to be effective (they weren’t killed early).<br>
    <b>How:</b> 1 if the ad has run ≥ 7 days; else 0.<br>
    duration_score = 1  if (now - delivery_timestamp) >= 7 days  else 0<br>
<br><br>
    6) is active score — current relevance<br>
    <b>Why:</b> Active ads are more actionable and typically reflect ongoing success/optimization.<br>
    <b>How:</b> 1 if the ad is currently active (fallback: any positive duration_h), else 0.<br>
    is_active_score = 1  if is_active (or duration_h > 0) else 0 <br>

## The sturcture of normalized data

| Column                | Type    | Description                           |
| --------------------- |---------| ------------------------------------- |
| `ad_id`               | int     | Unique ad identifier                  |
| `page_id`             | int     | Page identifier                       |
| `page_name`           | string  | Page name                             |
| `body`                | string  | Ad text body                          |
| `language`            | string  | Primary detected language             |
| `media_type`          | string  | Media type (e.g., image, video)       |
| `ad_snapshot_url`     | string  | Snapshot reference URL                |
| `create_timestamp`    | int     | Ad creation time (UNIX sec)           |
| `delivery_timestamp`  | int     | First delivery timestamp (UNIX sec)   |
| `stop_timestamp`      | float64 | End timestamp (UNIX sec), may be null |
| `languages`           | list    | List of detected languages            |
| `publisher_platforms` | list    | Platforms the ad was shown on         |
| `duration_hours`      | float   | Duration in hours   

## The sturcture of result CSV

| Column                | Type    | Description                           |
| --------------------- |---------| ------------------------------------- |
| `ad_id`               | int     | Unique ad identifier                  |
| `page_id`             | int     | Page identifier                       |
| `page_name`           | string  | Page name                             |
| `body`                | string  | Ad text body                          |
| `language`            | string  | Primary detected language             |
| `media_type`          | string  | Media type (e.g., image, video)       |
| `ad_snapshot_url`     | string  | Snapshot reference URL                |
| `create_timestamp`    | int     | Ad creation time (UNIX sec)           |
| `delivery_timestamp`  | int     | First delivery timestamp (UNIX sec)   |
| `stop_timestamp`      | float64 | End timestamp (UNIX sec), may be null |
| `languages`           | list    | List of detected languages            |
| `publisher_platforms` | list    | Platforms the ad was shown on         |
| `duration_hours`      | float   | Duration in hours                     |
| `language_score`      | float   | Scoring component                     |
| `cnt_platform_score`  | float   | Scoring component                     |
| `body_len_score`      | float   | Scoring component                     |
| `media_type_score`    | float   | Scoring component                     |
| `duration_score`      | int     | Scoring component                     |
| `is_active_score`     | int     | Scoring component                     |
| `score`               | float   | Final aggregated score                |
