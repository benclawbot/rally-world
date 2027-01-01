# V134 · Wider mobile steering dead zone

The horizontal touchscreen steering neutral range increases from ±7.5% to ±20% of the stick's horizontal throw. This helps a thumb held slightly off-centre while accelerating or braking to keep the vehicle straight. With the V133 stick size and horizontal travel, this corresponds to roughly ±12 CSS pixels in the example landscape viewport. Steering remains continuous and cubic-exponential beyond the neutral range; both ends still reach full lock. Vertical controls and desktop/controller handling are unchanged.

5,052 curve and real handler assertions passed, including neutral combined with full throttle and braking, full diagonal lock, independent handbrake, pointer cancellation and pause. Physical phone feel remains to be confirmed.
