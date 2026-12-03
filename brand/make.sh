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
  # Пересобирается только QR-плитка для аватаров из исходника snk-logo-qr.svg.
  rsvg-convert -w 512 -h 512 logo/snk-logo-qr.svg -o logo/export/snk-icon-qr-512.png
}

make_special_qr() {
  local name=$1 url=$2 label=$3 width overlay
  if [[ "${url}" == https://example.invalid/* || "${url}" == *PLACEHOLDER* || -z "${url}" ]]; then
    cat > "assets/qr-${name}-placeholder.svg" <<EOF
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" width="600" height="600">
  <rect x="0" y="0" width="600" height="600" fill="#E6E6E6"/>
  <rect x="16" y="16" width="568" height="568" fill="none" stroke="#013362" stroke-width="12"/>
  <text x="300" y="330" text-anchor="middle" font-family="Century Gothic, sans-serif"
        font-size="100" font-weight="bold" fill="#013362">${label}</text>
</svg>
EOF
    rsvg-convert -w 600 -h 600 "assets/qr-${name}-placeholder.svg" -o "assets/qr-${name}-logo.png"
    return
  fi
  qrencode -l H -s 8 -m 2 -o "assets/qr-${name}.png" "${url}"
  width=$(magick identify -format '%w' "assets/qr-${name}.png")
  overlay=$((width * 22 / 100))
  magick "assets/qr-${name}.png" \
    \( logo/export/snk-icon-qr-512.png -resize "${overlay}x${overlay}" \) \
    -gravity center -composite "assets/qr-${name}-logo.png"
  zbarimg --quiet --raw "assets/qr-${name}-logo.png" > /dev/null
}

generate_qr() {
  local name url width overlay
  for pair in "tg:${SNK_TELEGRAM}" "vk:${SNK_VK}" "repo:${SNK_REPO}"; do
    name=${pair%%:*}
    url=${pair#*:}
    qrencode -l H -s 8 -m 2 -o "assets/qr-${name}.png" "${url}"
    width=$(magick identify -format '%w' "assets/qr-${name}.png")
    overlay=$((width * 22 / 100))
    magick "assets/qr-${name}.png" \
      \( logo/export/snk-icon-qr-512.png -resize "${overlay}x${overlay}" \) \
      -gravity center -composite "assets/qr-${name}-logo.png"
    zbarimg --quiet --raw "assets/qr-${name}-logo.png" > /dev/null
  done
  make_special_qr form "${SNK_FORM_URL}" FORM
  make_special_qr faq "${SNK_FAQ_URL}" FAQ
  make_special_qr stream "${SNK_STREAM_URL}" LIVE
}

compile_templates() {
  local tex pages
  for tex in announcement-a4 post-portrait post-square presentation article document-a4 meeting-protocol brandbook poster-a4-v0 poster-a4-v1 poster-a4-v2 poster-a4-v3 poster-a4-v4 snk-faq; do
    (
      cd templates
      lualatex -interaction=nonstopmode -halt-on-error -output-directory=build "${tex}.tex" > /dev/null
      if [ "${tex}" = presentation ]; then
        lualatex -interaction=nonstopmode -halt-on-error -output-directory=build "${tex}.tex" > /dev/null
      fi
    )
    cp "templates/build/${tex}.pdf" "preview/${tex}.pdf"
  done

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
