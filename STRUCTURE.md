# Структура проекта

- `brand/` — общий публичный бренд-комплект: `templates` (шаблоны презентации и их зависимости `snk-lockup.sty`, `beamerthemeSNK.sty`, `beamerthemeSZGMU`…), `logo` (v2 + `archive/v1` + `archive/medinformatics-kit` + `export` + `export/web` + `figures` + `snk-logo-qr.svg`), `assets`, `generated`, `brand.env`, `make.sh`. Сборка: `bash brand/make.sh all`. Цель `logos` НЕ пересобирает v2 и не затирает `logo/export`.
- `events/<event>/` — отдельный каталог на каждое мероприятие (заседание СНК). Текущее: `events/snk-01-vedenie-v-medicinskuyu-statistiku/`.
- `scripts/` — проверки `check_slides.py`, `check_sync.py`, `lint_texts.py`, `verify_bf.py`, `post_pdf_to_images.py`. `ruff check scripts/`.
- Общие публичные материалы мероприятия лежат внутри `events/<event>/`.
