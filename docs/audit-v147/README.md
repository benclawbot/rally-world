# V147 — shared-start map marker correction
The shorter regional races Highland Hairpins, Lake Shore and Redstone Canyon
share exact route-start coordinates with three longer endurance events. V146
drawn pins were coincident; hit testing always chose the later endurance entry,
so the shorter entries could not be selected directly on the map. 

V147 retains all original world anchors and route geometry. A deterministic
screen-space placement separates the overlapping display pins, avoids other
visible markers, draws a short link to the real start, and uses an E symbol for
endurance races. Hit testing uses the same display positions as drawing. The
actual event launch, driving physics, weather, graphics and asset data are not
changed.

Verification: all eleven markers at 320, 480, 800, 1280 and 1920 CSS pixels,
including original 14/17px offsets; eighteen zoomed/panned pair checks at
320/800/1280 pixels (0.5 and 0.2 map scales) confirm original anchor coordinates
are shared, the display positions separate, and each click selects its own
event. The whole-map minimum separation at 320px is 33px; at desktop it is
38px. Original V146 runtime remains the static rollback.

The deterministic PC benchmark and actual Chromium software-renderer partial
recording/download passed on the exact V146 runtime; this does not measure the
user's hardware. 

A real local Chromium run of the exact candidate (software WebGL) loaded the
menu map and selected both shared Highland starts and Lake Shore through the
canvas handler. Further clicks did not complete within the software test
window; all eleven and all 18 zoomed pairs were independently exercised through
the production event handler in the source fixture. Physical-hardware
responsiveness is not established.
