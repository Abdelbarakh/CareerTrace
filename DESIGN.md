# CareerTrace design context

## North Star
A private, original Orbit career analytics console where every visual answers a real application question. The CT monogram and violet visual identity stay recognizable; data and meaningful status take precedence over decorative effects.

## Product register
Single analytical workspace, global job seekers, desktop and mobile, including Japanese language support (not a Japan-market-specific product). Existing translations remain canonical; Japanese uses a system Japanese-capable font. Platform-native select/date popups are intentional for mobile and accessibility.

## Tokens
The runtime owner is `docs/dashboard.css`, including `--bg`, `--panel`, `--fg`, `--muted`, `--line`, `--primary` and semantic chart colors. Light uses ice-blue and white with deep ink; dark uses navy surfaces and electric-blue accents. Blue = application activity, teal = response, green = offer, amber = rejection, indigo = interviews/withdrawal. Status has text as well as color. System typography, numeric tabular figures, 18px rounded cards, restrained borders, consistent spacing. The signature is a compact row of KPI cards with genuine data sparklines.

## Layout and motion
Persistent navigation on desktop, horizontal navigation and single chart column on mobile; two KPI columns on narrow screens. Charts provide visible values/legends. Empty or disconnected panels never invent data. Reduced motion is respected. Scrollbars remain visible and keyboard operable. A restrained blue gradient highlights the Gmail connection action. Area charts and sparklines use actual metrics, never fake activity. Mobile ledger rows become labelled cards. The terminal uses the same semantic metric colors, with plain-text and JSON modes.
