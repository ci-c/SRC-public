#!/usr/bin/env bash
# Сборка бренд-ассетов и шаблонов СНК. Запуск: bash brand/make.sh [target]
set -euo pipefail

cd "$(dirname "$0")"
# shellcheck source=brand.env
source brand.env

mkdir -p generated logo/export assets templates/build preview

target=${1:-all}

generate_brandinfo() {
  cat > generated/brandinfo.tex <<EOF
% Сгенерировано brand/make.sh из brand.env — не редактировать вручную.
\\newcommand{\\SNKName}{${SNK_NAME}}
\\newcommand{\\SNKShort}{${SNK_SHORT}}
\\newcommand{\\SNKUniversity}{${SNK_UNIVERSITY}}
\\newcommand{\\SNKAuthor}{${SNK_AUTHOR}}
\\newcommand{\\SNKRole}{${SNK_ROLE}}
\\newcommand{\\SNKEmail}{${SNK_EMAIL}}
\\newcommand{\\SNKStarostaTG}{\\url{${SNK_STAROSTA_TG}}}
\\newcommand{\\SNKCuratorName}{${SNK_CURATOR_NAME}}
\\newcommand{\\SNKCuratorEmail}{${SNK_CURATOR_EMAIL}}
\\newcommand{\\SNKTelegram}{\\url{${SNK_TELEGRAM}}}
\\newcommand{\\SNKVK}{\\url{${SNK_VK}}}
\\newcommand{\\SNKRepo}{\\url{${SNK_REPO}}}
\\newcommand{\\SNKFormURL}{\\url{${SNK_FORM_URL}}}
\\newcommand{\\SNKFaqDate}{${SNK_FAQ_DATE}}
\\newcommand{\\SNKMeetingDay}{${SNK_MEETING_DAY}}
\\newcommand{\\SNKMeetingTime}{${SNK_MEETING_TIME}}
\\newcommand{\\SNKMeetingFormat}{${SNK_MEETING_FORMAT}}
EOF
  if [[ "${SNK_STREAM_URL}" == https://example.invalid/* || "${SNK_STREAM_URL}" == *PLACEHOLDER* || -z "${SNK_STREAM_URL}" ]]; then
    cat >> generated/brandinfo.tex <<'EOF'
\newcommand{\SNKStreamLine}{Ссылка на видеоконференц-связь будет здесь}
EOF
  else
    cat >> generated/brandinfo.tex <<EOF
\\newcommand{\\SNKStreamLine}{\\url{${SNK_STREAM_URL}}}
EOF
  fi
  if [[ "${SNK_FORM_URL}" == https://example.invalid/* || "${SNK_FORM_URL}" == *PLACEHOLDER* || -z "${SNK_FORM_URL}" ]]; then
    cat >> generated/brandinfo.tex <<'EOF'
\newcommand{\SNKFormLine}{Ссылка на форму будет здесь}
EOF
  else
    cat >> generated/brandinfo.tex <<EOF
\\newcommand{\\SNKFormLine}{\\url{${SNK_FORM_URL}}}
EOF
  fi
  if [[ "${SNK_FAQ_URL}" == https://example.invalid/* || "${SNK_FAQ_URL}" == *PLACEHOLDER* || -z "${SNK_FAQ_URL}" ]]; then
    cat >> generated/brandinfo.tex <<'EOF'
\newcommand{\SNKFaqLine}{Ссылка на FAQ будет здесь}
EOF
  else
    cat >> generated/brandinfo.tex <<EOF
\\newcommand{\\SNKFaqLine}{\\url{${SNK_FAQ_URL}}}
EOF
  fi
  cat >> generated/brandinfo.tex <<EOF
\\newcommand{\\SNKEvent}{${SNK_EVENT}}
\\newcommand{\\SNKDate}{${SNK_DATE}}
\\newcommand{\\SNKPlace}{${SNK_PLACE}}
\\newcommand{\\SNKTopic}{${SNK_TOPIC}}
EOF
}

generate_logos() {
  # Знаки версии 2 поставляются готовыми в logo/export (snk-logo-<variant>.pdf,
  # snk-icon*.pdf) с исходниками SVG в logo/export/web. Версия 1 перенесена в
  # logo/archive/v1. Здесь НЕ пересобираем v2, чтобы не затирать готовые знаки.
  # Пересобирается только белый квадрат со знаком для центра QR из snk-logo-qr.svg.
  rsvg-convert -w 512 -h 512 logo/snk-logo-qr.svg -o logo/export/snk-icon-qr-512.png
}

render_qr() {
  local python
  python=$(cd ../scripts/qr && pwd)/.venv/bin/python
  "${python}" ../scripts/qr/generate.py "$1" "$2" "assets/qr-$1.png" "assets/qr-$1-logo.png"
  "${python}" ../scripts/qr/generate.py --dark "$1" "$2" "assets/qr-$1-dark.png" "assets/qr-$1-logo-dark.png"
}

make_special_qr() {
  local name=$1 url=$2 label=$3 bg dark_bg frame accent font
  if [[ "${url}" == https://example.invalid/* || "${url}" == *PLACEHOLDER* || -z "${url}" ]]; then
    bg=$(python3 -c 'import json; print(json.load(open("../scripts/qr/config.json"))["placeholder"]["background"])')
    dark_bg=$(python3 -c 'import json; print(json.load(open("../scripts/qr/config.json"))["dark"]["colorLight"])')
    frame=$(python3 -c 'import json; print(json.load(open("../scripts/qr/config.json"))["placeholder"]["frame"])')
    accent=$(python3 -c 'import json; print(json.load(open("../scripts/qr/config.json"))["placeholder"]["accent"])')
    font=$(python3 -c 'import json; print(json.load(open("../scripts/qr/config.json"))["placeholder"]["font"])')
    for pair in "light:${bg}:qr-${name}-placeholder.svg:qr-${name}-logo.png" \
                "dark:${dark_bg}:qr-${name}-placeholder-dark.svg:qr-${name}-logo-dark.png"; do
      local theme theme_bg svg png
      IFS=: read -r theme theme_bg svg png <<< "${pair}"
      cat > "assets/${svg}" <<EOF
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" width="600" height="600">
  <rect x="0" y="0" width="600" height="600" fill="${theme_bg}"/>
  <rect x="36" y="36" width="528" height="528" fill="none" stroke="${frame}" stroke-width="12"/>
  <circle cx="300" cy="150" r="24" fill="${accent}"/>
  <text x="300" y="360" text-anchor="middle" font-family="${font}"
        font-size="100" font-weight="bold" fill="${frame}">${label}</text>
</svg>
EOF
      rsvg-convert -w 600 -h 600 "assets/${svg}" -o "assets/${png}"
    done
    return
  fi
  render_qr "${name}" "${url}"
}

generate_qr() {
  local name url
  if [[ ! -x ../scripts/qr/.venv/bin/python ]]; then
    echo "Нужны зависимости QR: cd ../scripts/qr && uv venv && uv pip install -r requirements.txt" >&2
    exit 1
  fi
  rsvg-convert -w 512 -h 512 logo/snk-logo-qr.svg -o logo/export/snk-icon-qr-512.png
  for pair in "tg:${SNK_TELEGRAM}" "vk:${SNK_VK}" "repo:${SNK_REPO}"; do
    name=${pair%%:*}
    url=${pair#*:}
    render_qr "${name}" "${url}"
  done
  make_special_qr form "${SNK_FORM_URL}" FORM
  make_special_qr faq "${SNK_FAQ_URL}" FAQ
  make_special_qr stream "${SNK_STREAM_URL}" LIVE
}

compile_templates() {
  local tex pages
  for tex in announcement-a4 post-portrait post-square presentation article document-a4 meeting-protocol brandbook poster-a4-v0 poster-a4-v1 poster-a4-v2 poster-a4-v3 poster-a4-v4; do
    (
      cd templates
      lualatex -interaction=nonstopmode -halt-on-error -output-directory=build "${tex}.tex" > /dev/null
      if [ "${tex}" = presentation ]; then
        lualatex -interaction=nonstopmode -halt-on-error -output-directory=build "${tex}.tex" > /dev/null
      fi
    )
    cp "templates/build/${tex}.pdf" "preview/${tex}.pdf"
  done

  # FAQ-исходник лежит в корневой папке faq/, сборка идёт оттуда.
  (
    cd ../faq
    lualatex -interaction=nonstopmode -halt-on-error -output-directory=../brand/templates/build snk-faq.tex > /dev/null
    lualatex -interaction=nonstopmode -halt-on-error -output-directory=../brand/templates/build snk-faq.tex > /dev/null
  )
  cp "templates/build/snk-faq.pdf" "preview/snk-faq.pdf"

  python3 ../scripts/post_pdf_to_images.py --pdf-dir preview --out-dir preview > /dev/null

  for tex in announcement-a4 post-portrait post-square article poster-a4-v0 poster-a4-v1 poster-a4-v2 poster-a4-v3 poster-a4-v4; do
    pages=$(pdfinfo "preview/${tex}.pdf" | awk '/^Pages:/{print $2}')
    if [ "${pages}" != 1 ]; then
      echo "Ошибка: ${tex}.pdf должен быть на одной странице, получено ${pages}." >&2
      exit 1
    fi
  done

  # Составная проверка: шаблоны не должны давать переполнение или потерю глифов.
  if grep -hE 'Overfull \\hbox|Missing character' templates/build/*.log; then
    echo 'Ошибка: в шаблонах есть переполнение или отсутствующие глифы.' >&2
    exit 1
  fi
}

case "${target}" in
  logos) generate_logos ;;
  qr) generate_qr ;;
  info) generate_brandinfo ;;
  templates) generate_brandinfo; compile_templates ;;
  # Знаки версии 2 поставляются готовыми; цель logos пересобирает только v1.
  all) generate_brandinfo; generate_qr; compile_templates ;;
  *) echo "Неизвестная цель: ${target}" >&2; exit 1 ;;
esac
