# Third-party licenses

letbe-ds bundles the following third-party assets. Their licenses are preserved below; the original copyright notices remain in each asset directory.

| Asset | Project | License | Files |
|---|---|---|---|
| Icons (outlined + filled) | [Lucide](https://lucide.dev/) | ISC | [`assets/icons/`](./assets/icons/) — see [`assets/icons/LICENSE.txt`](./assets/icons/LICENSE.txt) |
| Brand/logo icons | [Simple Icons](https://simpleicons.org/) | CC0 1.0 | [`assets/icons/`](./assets/icons/) — 36 brand glyphs (tiktok, x-logo, instagram, facebook, youtube, github, spotify, discord, claude, linux, …); see [`assets/icons/LICENSE.txt`](./assets/icons/LICENSE.txt) |
| slack.svg, linkedin.svg, twitter.svg | [Bootstrap Icons](https://icons.getbootstrap.com/) | MIT | [`assets/icons/slack.svg`](./assets/icons/slack.svg), [`linkedin.svg`](./assets/icons/linkedin.svg), [`twitter.svg`](./assets/icons/twitter.svg) — see [`assets/icons/LICENSE.txt`](./assets/icons/LICENSE.txt) |
| Country flags | [circle-flags by HatScripts](https://github.com/HatScripts/circle-flags) | MIT | [`assets/flags/`](./assets/flags/) — see [`assets/flags/LICENSE.txt`](./assets/flags/LICENSE.txt) |
| Typeface (sans) | [Inter](https://github.com/rsms/inter) 4.001, variable | SIL OFL 1.1 | [`assets/fonts/`](./assets/fonts/) `inter-latin.woff2`, `inter-latin-ext.woff2`. See [`assets/fonts/OFL-Inter.txt`](./assets/fonts/OFL-Inter.txt) |
| Typeface (mono) | [Roboto Mono](https://github.com/googlefonts/robotomono) 3.001, variable | SIL OFL 1.1 | [`assets/fonts/`](./assets/fonts/) `roboto-mono-latin.woff2`, `roboto-mono-latin-ext.woff2`. See [`assets/fonts/OFL-RobotoMono.txt`](./assets/fonts/OFL-RobotoMono.txt) |

Modifications are limited to house-format normalization (whitespace, stripped license comments/`class`/`title` attributes, `width`/`height`/`fill="currentColor"` attributes) — all within what each license permits. The Lucide set also predates Lucide 1.0's removal of brand icons, so six legacy brand glyphs (facebook, instagram, twitter, linkedin, github, youtube) remain from older Lucide releases under the same ISC license.

The two fonts are the Latin and Latin Extended subsets of Inter and Roboto Mono in WOFF2 format, with their font names unchanged. The SIL Open Font License allows this, and neither font has a Reserved Font Name. The fonts are not under the MIT license that covers the rest of letbe-ds: they stay under the OFL, and they may not be sold on their own.

**Trademark note (brand icons):** the Simple Icons / Bootstrap Icons SVG *code* is freely licensed (CC0 / MIT), but the logos depicted are trademarks of their respective owners. Using a brand's logo is subject to that brand's own guidelines — this applies to consumers of letbe-ds too.

If you fork or redistribute letbe-ds, keep these notices, the `LICENSE.txt` files in `assets/icons/` and `assets/flags/`, and the `OFL-Inter.txt` and `OFL-RobotoMono.txt` files in `assets/fonts/` intact. That is the only thing their licenses ask of you. If you copy only the fonts, copy their OFL file with them.

---

## Lucide — ISC License

```
Copyright (c) 2022 Lucide Contributors

Permission to use, copy, modify, and/or distribute this software for any
purpose with or without fee is hereby granted, provided that the above
copyright notice and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
```

## Simple Icons — CC0 1.0 Universal

```
CC0 1.0 Universal (Public Domain Dedication)

To the extent possible under law, the Simple Icons contributors have waived
all copyright and related or neighboring rights to the Simple Icons SVG code.
Full text: https://creativecommons.org/publicdomain/zero/1.0/

Note from the Simple Icons project: the SVG paths are CC0, but brand logos
remain subject to the trademark and usage guidelines of their respective
owners.
```

## Bootstrap Icons — MIT License

```
Copyright (c) 2019-2024 The Bootstrap Authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```

## circle-flags (HatScripts) — MIT License

```
Copyright (c) 2020 HatScripts

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```

## Inter and Roboto Mono: SIL Open Font License 1.1

The same license text ships next to each font, in `assets/fonts/OFL-Inter.txt` and `assets/fonts/OFL-RobotoMono.txt`.

```
Copyright 2016 The Inter Project Authors (https://github.com/rsms/inter)
Copyright 2015 The Roboto Mono Project Authors (https://github.com/googlefonts/robotomono)

This Font Software is licensed under the SIL Open Font License, Version 1.1.
This license is copied below, and is also available with a FAQ at:
https://openfontlicense.org


-----------------------------------------------------------
SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007
-----------------------------------------------------------

PREAMBLE
The goals of the Open Font License (OFL) are to stimulate worldwide
development of collaborative font projects, to support the font creation
efforts of academic and linguistic communities, and to provide a free and
open framework in which fonts may be shared and improved in partnership
with others.

The OFL allows the licensed fonts to be used, studied, modified and
redistributed freely as long as they are not sold by themselves. The
fonts, including any derivative works, can be bundled, embedded, 
redistributed and/or sold with any software provided that any reserved
names are not used by derivative works. The fonts and derivatives,
however, cannot be released under any other type of license. The
requirement for fonts to remain under this license does not apply
to any document created using the fonts or their derivatives.

DEFINITIONS
"Font Software" refers to the set of files released by the Copyright
Holder(s) under this license and clearly marked as such. This may
include source files, build scripts and documentation.

"Reserved Font Name" refers to any names specified as such after the
copyright statement(s).

"Original Version" refers to the collection of Font Software components as
distributed by the Copyright Holder(s).

"Modified Version" refers to any derivative made by adding to, deleting,
or substituting -- in part or in whole -- any of the components of the
Original Version, by changing formats or by porting the Font Software to a
new environment.

"Author" refers to any designer, engineer, programmer, technical
writer or other person who contributed to the Font Software.

PERMISSION & CONDITIONS
Permission is hereby granted, free of charge, to any person obtaining
a copy of the Font Software, to use, study, copy, merge, embed, modify,
redistribute, and sell modified and unmodified copies of the Font
Software, subject to the following conditions:

1) Neither the Font Software nor any of its individual components,
in Original or Modified Versions, may be sold by itself.

2) Original or Modified Versions of the Font Software may be bundled,
redistributed and/or sold with any software, provided that each copy
contains the above copyright notice and this license. These can be
included either as stand-alone text files, human-readable headers or
in the appropriate machine-readable metadata fields within text or
binary files as long as those fields can be easily viewed by the user.

3) No Modified Version of the Font Software may use the Reserved Font
Name(s) unless explicit written permission is granted by the corresponding
Copyright Holder. This restriction only applies to the primary font name as
presented to the users.

4) The name(s) of the Copyright Holder(s) or the Author(s) of the Font
Software shall not be used to promote, endorse or advertise any
Modified Version, except to acknowledge the contribution(s) of the
Copyright Holder(s) and the Author(s) or with their explicit written
permission.

5) The Font Software, modified or unmodified, in part or in whole,
must be distributed entirely under this license, and must not be
distributed under any other license. The requirement for fonts to
remain under this license does not apply to any document created
using the Font Software.

TERMINATION
This license becomes null and void if any of the above conditions are
not met.

DISCLAIMER
THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT
OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL THE
COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL
DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM
OTHER DEALINGS IN THE FONT SOFTWARE.
```
