#!/usr/bin/env bash
# Draw the race positions without any system fonts. Run from the repository root.
set -eu
mkdir -p assets/places
digits=(
'M16 22 41 3H70V97H37V35L16 49Z'
'M2 33V20Q2 3 22 3H59Q79 3 79 20V39Q79 49 66 56L31 74H79V97H1V73Q1 64 13 57L50 36V26H30V33Z'
'M1 3H79V24L54 42H62Q79 42 79 58V79Q79 97 60 97H19Q1 97 1 80V68H30V75H50V61H21V45L48 26H1Z'
'M31 3H60L29 58H47V37H73V58H83V79H73V97H45V79H0V58Z'
'M4 3H77V25H31L30 38H58Q79 38 79 57V78Q79 97 59 97H20Q0 97 0 78V70H29V76H50V59H1Z'
'M76 3V25H34Q29 25 29 31V38H60Q79 38 79 55V79Q79 97 60 97H20Q0 97 0 78V25Q0 3 23 3ZM29 58V76H50V58Z'
'M0 3H79V26L45 97H12L49 27H26V39H0Z'
'M21 3H58Q78 3 78 19V33Q78 44 68 48Q80 52 80 64V79Q80 97 61 97H19Q0 97 0 79V64Q0 52 12 48Q2 44 2 33V19Q2 3 21 3ZM30 23V38H50V23ZM29 58V76H51V58Z'
)
letters=(
'M14 0H3L0 3V10L3 13H9V17H0V22H12L15 19V11L12 8H6V5H14ZM17 0H34V5H29V22H22V5H17Z'
'M0 0H6L11 10V0H17V22H11L6 12V22H0ZM20 0H32L37 5V17L32 22H20ZM26 5V17H30L31 16V6L30 5Z'
'M0 0H14L17 3V11L14 14L18 22H11L8 15H6V22H0ZM6 5V10H11V5ZM20 0H32L37 5V17L32 22H20ZM26 5V17H30L31 16V6L30 5Z'
'M0 0H17V5H12V22H5V5H0ZM19 0H25V8H31V0H37V22H31V13H25V22H19Z'
)
palettes=(
'fffbd1 ffd92a ff9700 ac4308'
'f6ffff d4ebff 8cb4e9 455598'
'fff1c0 ffa364 e66532 8d3140'
'dafffd 4ff3ff 0ab6ff 2054b0'
'e3ffcf 94ef75 2fd59a 177f77'
'fff1ff eeafff b785ff 6b42c1'
'fff8fb ff9db8 ff5786 af2853'
'e6edff a5bde0 7386b9 45497f'
)
for i in "${!digits[@]}"; do
    read -r top mid toe rim <<<"${palettes[i]}"
    cat <<SVG | rsvg-convert -w 570 -h 420 >"assets/places/$((i+1)).png"
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 190 140" stroke-linejoin="round" fill-rule="evenodd">
<defs>
  <path id="digit" d="${digits[i]}"/>
  <linearGradient id="face" x2="0" y2="1">
    <stop stop-color="#$top"/><stop offset=".42" stop-color="#$mid"/>
    <stop offset=".43" stop-color="#$toe"/><stop offset=".96" stop-color="#$mid"/>
  </linearGradient>
</defs>
<g transform="translate(62 16) skewX(-12)">
  <path d="M-34 30H17V75H-21L-14 65H-28L-17 50H-44Z" fill="#10162f" stroke="#10162f" stroke-width="6"/>
  <path d="M-34 31H10V42H-41ZM-23 52H6V59H-28ZM-13 68H9V73H-17Z" fill="#$mid"/>
  <use xlink:href="#digit" y="6" stroke="#10162f" stroke-width="16"/>
  <use xlink:href="#digit" stroke="#10162f" stroke-width="15"/>
  <use xlink:href="#digit" y="5" stroke="#$rim" stroke-width="6"/>
  <use xlink:href="#digit" stroke="#fff" stroke-width="5"/>
  <use xlink:href="#digit" stroke="#$top" stroke-width="2" fill="url(#face)"/>
  <path d="M84 52H127L132 57V90L125 97H84Z" fill="#10162f" stroke="#10162f" stroke-width="6"/>
  <path d="M88 89H129L124 95H88Z" fill="#$mid"/>
  <path transform="translate(89 60)" fill="#fff" d="${letters[i<3?i:3]}"/>
  <path d="M72 -13Q74 0 87 2Q74 4 72 17Q70 4 57 2Q70 0 72 -13Z" fill="white"/>
</g></svg>
SVG
done
