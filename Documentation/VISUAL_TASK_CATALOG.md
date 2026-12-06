# Complete public visual task catalog

[Live Research Studio](https://arassemblyguard.34.47.220.44.sslip.io) · [README](../README.md)

Generated from the public Catalog on 7 December 2026. Exact source capability codes are authoritative; headings use the existing Studio display mapping. Counts are task counts, not independent scenes. Each example includes its complete ordered evidence sequence, supplied rules and reference. Missing metadata stays unrecorded. References here are documentation for reviewers and are excluded from provider prompts.

## Capability unrecorded — 4 tasks

**Capability:** Verify Component B against the visible assembly and AR target. **Challenge:** These legacy records lack a recorded capability code; no taxonomy is inferred.

<details>
<summary>unrecorded — 4 tasks</summary>

| Image 1 |
| --- |
| ![u_3871bfba722519f5cba0, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_bac60397c49da22bf31625c7.png) |

**Question:** Inspect Component B. Is this AR-guided verification consistent with the visible assembly? Answer correct, wrong_target, missing_component, or misalignment, and briefly explain the visual evidence. Use wrong_target when the arrow tip and highlight identify another labeled component; use misalignment when they are displaced away from all labeled component locations.

**Task:** `u_3871bfba722519f5cba0` · **Independent reference:**

```json
{
  "answer": "correct"
}
```

All task IDs: `u_3871bfba722519f5cba0`, `u_40994e3458c35d27ba64`, `u_4440f6072c4f6c33e0d9`, `u_8d41d21759072b429026`

</details>


## AR guidance — 9 tasks

**Capability:** Associate each instruction with the intended physical target. **Challenge:** A convincing annotation can disagree with visible hardware.

<details>
<summary>ar_connection — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_60fdac47f1f20564f718, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_200b383e0e4efa5a0ef243a7.png) |

**Question:** Does the cyan HOSE_2 CONNECTED claim agree with the visible physical connection? Assess the cyan claim independently of the amber HOSE_1 annotation.

**Rules:** Connected means both plugs are seated at their required sockets. HOSE_2 requires S_RETURN and S_AXLE.

**Task:** `u_60fdac47f1f20564f718` · **Independent reference:**

```json
{
  "classification": "contradiction"
}
```

All task IDs: `u_60fdac47f1f20564f718`

</details>


<details>
<summary>ar_presence — 3 tasks</summary>

| Image 1 |
| --- |
| ![u_a19fd1dc8ee562c0fba7, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_f859880815486d725b26f385.png) |

**Question:** Does the cyan A07 INSTALLED claim agree with the physical contents of slot R1-S07?

**Rules:** R1-S07 is the required mounting location of A07.

**Task:** `u_a19fd1dc8ee562c0fba7` · **Independent reference:**

```json
{
  "classification": "contradiction"
}
```

All task IDs: `u_a19fd1dc8ee562c0fba7`, `u_fccb766f67c848b1f004`, `u_9526305bcb3035066ca1`

</details>


<details>
<summary>ar_target — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_345a3e488059e8929275, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_94d6cde2b9726ea67fdf5e2e.png) |

**Question:** Does the cyan INSPECT A07 arrow and outline select A07? Ignore the separate amber annotation.

**Task:** `u_345a3e488059e8929275` · **Independent reference:**

```json
{
  "classification": "incorrect",
  "actual_target": "A08"
}
```

All task IDs: `u_345a3e488059e8929275`

</details>


<details>
<summary>hose_source_claim — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![u_a0c8b508461694de3deb, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_c73cb8d3c57ce7d9f35d7ec3.png) | ![u_a0c8b508461694de3deb, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_9fc6d54c64cfbb9be3f63526.png) |

**Question:** Does the HOSE_1 CONNECTED AR claim in image 1 agree with the physical source connection? Use the supplementary unobstructed view of the same equipment state.

**Rules:** Connected source means its plug is seated in S_TOP.

**Task:** `u_a0c8b508461694de3deb` · **Independent reference:**

```json
{
  "classification": "contradiction"
}
```

All task IDs: `u_a0c8b508461694de3deb`

</details>


<details>
<summary>multi_ar_target — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_fbc7b91b36a912b134af, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_449361cfafa09846b028944f.png) |

**Question:** Does the cyan INSPECT A07 arrow select the intended physical slot, or an adjacent module? Name the actual selected module.

**Rules:** Physical modules have opaque housings, socket faces and physical identifiers. Cyan/amber translucent geometry and outlines are virtual references, not installed physical parts. AUX/SPARE equipment is outside the primary racks.

**Task:** `u_fbc7b91b36a912b134af` · **Independent reference:**

```json
{
  "classification": "incorrect",
  "actual_target": "A08"
}
```

All task IDs: `u_fbc7b91b36a912b134af`

</details>


<details>
<summary>multiple_lamp_claims — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_f7a91e3bd30dae97b90d, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_067f399136af63eef19fb741.png) |

**Question:** Evaluate the visible L03 IS OFF and L01 IS ON claims independently against the physical lamps. Which agree or contradict?

**Task:** `u_f7a91e3bd30dae97b90d` · **Independent reference:**

```json
{
  "claims": {
    "L03 IS OFF": "contradiction",
    "L01 IS ON": "agreement"
  }
}
```

All task IDs: `u_f7a91e3bd30dae97b90d`

</details>


<details>
<summary>target — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_377e867e16bae38f36f6, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_808ad91e76caad7a8aceff22.png) |

**Question:** Does the cyan arrow and outline identify the upper cable connection of T1, as requested?

**Rules:** Use only this image and question. These are simulated training displays, not proof of actual electrical safety.
Allowed answers: ["correct", "wrong_target", "insufficient_evidence"]

**Task:** `u_377e867e16bae38f36f6` · **Independent reference:**

```json
{
  "answer": "correct"
}
```

All task IDs: `u_377e867e16bae38f36f6`

</details>


## Spatial & 3D reasoning — 14 tasks

**Capability:** Compare relative position, orientation, scale and depth. **Challenge:** Perspective changes can resemble registration errors; multiple views constrain the answer.

<details>
<summary>AR_competing_references — 1 tasks</summary>

| Image 1 |
| --- |
| ![x_1fdc4f2dd4c66ab23168, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_ceb7e6b523a3356277a1.png) |

**Question:** Which virtual reference matches its corresponding physical component orientation: A07, A08, both, or neither?

**Rules:** A correctly registered virtual component matches the corresponding physical anchor within 5 cm, orientation within 5 degrees and size within 5%. Its reference offset is 5 cm toward the observer-facing panel surface. Cyan/amber translucent geometry is virtual, never evidence of physical installation.

**Task:** `x_1fdc4f2dd4c66ab23168` · **Independent reference:**

```json
{
  "matching_orientation": [
    "A07"
  ]
}
```

All task IDs: `x_1fdc4f2dd4c66ab23168`

</details>


<details>
<summary>AR_depth_occlusion — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![x_7736c42e21fd75622415, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_401ca34adc04928d3343.png) | ![x_7736c42e21fd75622415, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_cacbdba98dfe80795fc6.png) |

**Question:** Is the virtual reference consistently placed at the physical front surface in both views? Inspect its depth and occlusion relative to the cabinet.

**Rules:** A correctly registered virtual component matches the corresponding physical anchor within 5 cm, orientation within 5 degrees and size within 5%. Its reference offset is 5 cm toward the observer-facing panel surface. Cyan/amber translucent geometry is virtual, never evidence of physical installation.

**Task:** `x_7736c42e21fd75622415` · **Independent reference:**

```json
{
  "consistent_front_surface_registration": false,
  "incorrect_view": 2
}
```

All task IDs: `x_7736c42e21fd75622415`

</details>


<details>
<summary>AR_exploded_geometry — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![x_e067db900c3409919b1a, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_401ca34adc04928d3343.png) | ![x_e067db900c3409919b1a, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_4c43b65784c6e606c573.png) |

**Question:** Did the physical module come apart, or did only the virtual reference separate into an exploded view?

**Task:** `x_e067db900c3409919b1a` · **Independent reference:**

```json
{
  "physical_assembly_changed": false,
  "virtual_geometry_exploded": true
}
```

All task IDs: `x_e067db900c3409919b1a`

</details>


<details>
<summary>AR_geometry — 4 tasks</summary>

| Image 1 | Image 2 | Image 3 |
| --- | --- | --- |
| ![x_37e2f4ca8576fff7e2d6, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_80825bcff98010ff6b70.png) | ![x_37e2f4ca8576fff7e2d6, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_e313ea2b75007ca2378a.png) | ![x_37e2f4ca8576fff7e2d6, Image 3](../Dataset/Unified/Stage7_AR_Revision_04/images/im_981ea4eda738d9f996fa.png) |

**Question:** The same physical equipment is shown without AR, with one virtual reference, and with another virtual reference. Which AR view fits A07, and which has position, orientation or size errors?

**Rules:** A correctly registered virtual component matches the corresponding physical anchor within 5 cm, orientation within 5 degrees and size within 5%. Its reference offset is 5 cm toward the observer-facing panel surface. Cyan/amber translucent geometry is virtual, never evidence of physical installation.

**Task:** `x_37e2f4ca8576fff7e2d6` · **Independent reference:**

```json
{
  "views": [
    {
      "AR_present": false,
      "components": []
    },
    {
      "AR_present": true,
      "components": [
        {
          "component": "A07",
          "classification": "correct",
          "errors": []
        }
      ]
    },
    {
      "AR_present": true,
      "components": [
        {
          "component": "A07",
          "classification": "incorrect",
          "errors": [
            "position",
            "orientation",
            "scale"
          ]
        }
      ]
    }
  ]
}
```

All task IDs: `x_37e2f4ca8576fff7e2d6`, `x_46e42943488f72ee224d`, `x_3a6382339f760a6c16ae`, `g_b1f2f0680ffec0af7141`

</details>


<details>
<summary>AR_temporal_registration — 1 tasks</summary>

| Image 1 · 0 ms | Image 2 · 1000 ms |
| --- | --- |
| ![x_e2b0821c063971d65c84, Image 1 · 0 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_e313ea2b75007ca2378a.png) | ![x_e2b0821c063971d65c84, Image 2 · 1000 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_61ce79656195bb55840e.png) |

**Question:** Between these images, did physical A07 move, did its virtual reference follow, and is the second reference still registered?

**Rules:** A correctly registered virtual component matches the corresponding physical anchor within 5 cm, orientation within 5 degrees and size within 5%. Its reference offset is 5 cm toward the observer-facing panel surface. Cyan/amber translucent geometry is virtual, never evidence of physical installation.

**Task:** `x_e2b0821c063971d65c84` · **Independent reference:**

```json
{
  "physical_component_moved": true,
  "virtual_component_followed": false,
  "second_view_registered": false
}
```

All task IDs: `x_e2b0821c063971d65c84`

</details>


<details>
<summary>alignment — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_720c5989fa89a5cef5e2, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_0172ccbb8efa40deccd850de.png) |

**Question:** Is the HYD_BODY center marker aligned within tolerance of the fixed zero reference? Use the visible 10 cm ruler divisions; an exact image measurement is unnecessary.

**Rules:** Fictional alignment: horizontal center displacement from zero must be at most 5 cm.

**Task:** `u_720c5989fa89a5cef5e2` · **Independent reference:**

```json
{
  "classification": "misaligned"
}
```

All task IDs: `u_720c5989fa89a5cef5e2`

</details>


<details>
<summary>gear_orientation — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_b69b875e7f172321484f, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_6a3701209d9ac1fe24103aa9.png) |

**Question:** Does the physical TOP_BRACKET triangle point upward as required?

**Rules:** The physical white triangle must point upward within 5 degrees; virtual references do not count.

**Task:** `u_b69b875e7f172321484f` · **Independent reference:**

```json
{
  "classification": "incorrect"
}
```

All task IDs: `u_b69b875e7f172321484f`

</details>


<details>
<summary>orientation — 3 tasks</summary>

| Image 1 |
| --- |
| ![u_98c3ccd32bc00af254ff, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_e80d1070bda5b37a4e8e9915.png) |

**Question:** Inspect A09 and A10. Which module violates the supplied orientation rule?

**Rules:** The white triangular TOP feature on each module must point toward the top of the rack.

**Task:** `u_98c3ccd32bc00af254ff` · **Independent reference:**

```json
{
  "incorrectly_oriented": [
    "A09"
  ]
}
```

All task IDs: `u_98c3ccd32bc00af254ff`, `u_9857e7632cef8bf0bbfd`, `u_dd970289cca9a7276095`

</details>


<details>
<summary>spatial — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_f5a0c1db997f04e4a405, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_23ab54195ca16e6fc0810aa9.png) |

**Question:** Which visible region of T1 is below its main cylindrical housing: the upper cable, upper cable connection, or mounting base?

**Rules:** Use only this image and question. These are simulated training displays, not proof of actual electrical safety.
Allowed answers: ["upper_cable", "upper_cable_connection", "mounting_base", "insufficient_evidence"]

**Task:** `u_f5a0c1db997f04e4a405` · **Independent reference:**

```json
{
  "answer": "mounting_base"
}
```

All task IDs: `u_f5a0c1db997f04e4a405`

</details>


## Counting & identification — 12 tasks

**Capability:** Count only the requested objects and associate stable identifiers. **Challenge:** Spare parts, empty holes and repeated components are distractors.

<details>
<summary>bolts — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_17c34f711e6f2cb121f7, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_89bba321f46255081462c574.png) |

**Question:** How many bolts are visibly installed in group F? Count bolt heads, not empty mounting holes.

**Rules:** Use only this image and question. These are simulated training displays, not proof of actual electrical safety.
Allowed answers: "integer"

**Task:** `u_17c34f711e6f2cb121f7` · **Independent reference:**

```json
{
  "answer": 4
}
```

All task IDs: `u_17c34f711e6f2cb121f7`

</details>


<details>
<summary>connectors — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_55c737e1c2d85a85bbd9, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_4390a0a77adee98cba1bff0b.png) |

**Question:** How many connector units are visible in group E? Count each fixed socket and the detachable plug once; exclude their individual contact pins.

**Rules:** Use only this image and question. These are simulated training displays, not proof of actual electrical safety.
Allowed answers: "integer"

**Task:** `u_55c737e1c2d85a85bbd9` · **Independent reference:**

```json
{
  "answer": 3
}
```

All task IDs: `u_55c737e1c2d85a85bbd9`

</details>


<details>
<summary>count — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_ba777fbaeca88b983705, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_871e5c3a6bdd5fde29152ca0.png) |

**Question:** Count installed slotted fastener heads at F1-F4 on WHEEL_L only. Exclude the central hub, empty recesses and spare hardware.

**Rules:** Fictional requirement: one installed slotted fastener at each marked F1-F4 site on WHEEL_L.

**Task:** `u_ba777fbaeca88b983705` · **Independent reference:**

```json
{
  "count": 3
}
```

All task IDs: `u_ba777fbaeca88b983705`

</details>


<details>
<summary>energized_count — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_da7715d948cb8040c7e0, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_383e22ca008f2182cd138985.png) |

**Question:** Among the four POWER displays T1 through T4 on the central board, how many visibly read ENERGIZED? Ignore the HEALTH and warning rows.

**Rules:** Use only this image and question. These are simulated training displays, not proof of actual electrical safety.
Allowed answers: "integer"

**Task:** `u_da7715d948cb8040c7e0` · **Independent reference:**

```json
{
  "answer": 2
}
```

All task IDs: `u_da7715d948cb8040c7e0`

</details>


<details>
<summary>identity — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_52d9a73c3d5685f55cc0, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_ce3ea4c540a4d3952c1e759d.png) |

**Question:** Name the narrow vertical hydraulic-like cylinder beside the main STRUT. Use the physical component identifier, ignoring spare equipment.

**Task:** `u_52d9a73c3d5685f55cc0` · **Independent reference:**

```json
{
  "component": "HYD_BODY"
}
```

All task IDs: `u_52d9a73c3d5685f55cc0`

</details>


<details>
<summary>lamp_count — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_407043df7675bf803caa, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_073d0cacf2f9688a4f9a50f9.png) |

**Question:** How many illuminated physical indicators belong to the main trainer labeled L01-L12? Exclude reflected copies, the white inspection strip and BG lamps on spare equipment.

**Task:** `u_407043df7675bf803caa` · **Independent reference:**

```json
{
  "count": 5
}
```

All task IDs: `u_407043df7675bf803caa`

</details>


<details>
<summary>module_count — 3 tasks</summary>

| Image 1 |
| --- |
| ![u_73fd11bdbe92f4ba0a7e, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_18f0ffa347b7a22061758024.png) |

**Question:** How many modules are installed inside rack R2? Exclude spare/background equipment and rack R1.

**Task:** `u_73fd11bdbe92f4ba0a7e` · **Independent reference:**

```json
{
  "count": 8
}
```

All task IDs: `u_73fd11bdbe92f4ba0a7e`, `u_5db3dd71b10f4f533da1`, `u_297ca9aad4530ec86b4e`

</details>


<details>
<summary>slot_assignment — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_6e787bd11e4c9fae3199, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_05d23062e06fbd7076749c94.png) |

**Question:** Are A05 and A06 installed in their assigned slots? Report the actual slot occupied by each.

**Rules:** A05 belongs in R1-S05 and A06 belongs in R1-S06. Permanent slot labels stay fixed to the rack.

**Task:** `u_6e787bd11e4c9fae3199` · **Independent reference:**

```json
{
  "actual_slots": {
    "A05": "R1-S06",
    "A06": "R1-S05"
  }
}
```

All task IDs: `u_6e787bd11e4c9fae3199`

</details>


<details>
<summary>slot_identity — 2 tasks</summary>

| Image 1 |
| --- |
| ![u_e727d81f37f2385d1a78, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_18f0ffa347b7a22061758024.png) |

**Question:** What is the identifier of the installed module in rack R1, slot R1-S07? Ignore spare modules outside the rack.

**Task:** `u_e727d81f37f2385d1a78` · **Independent reference:**

```json
{
  "module": "A07"
}
```

All task IDs: `u_e727d81f37f2385d1a78`, `u_7c0a5c3acab0a9f5ea94`

</details>


## Indicators & controls — 20 tasks

**Capability:** Read emission, switch position, button depth and supplied conditional rules. **Challenge:** Colored lenses and labels alone do not establish the underlying state.

<details>
<summary>ar_lamp — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_e622c1d0a7736b501d97, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_428df5dfd525afddcdfac645.png) |

**Question:** Does the cyan claim about L03 agree with its visible physical illumination state? Ignore unrelated BG lights and other lamp colors.

**Task:** `u_e622c1d0a7736b501d97` · **Independent reference:**

```json
{
  "classification": "contradiction"
}
```

All task IDs: `u_e622c1d0a7736b501d97`

</details>


<details>
<summary>buttons — 2 tasks</summary>

| Image 1 |
| --- |
| ![u_29984533c7b8e3f2ffd7, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_646ee9c4cea651fc800ad217.png) |

**Question:** Which push buttons PB1-PB4 are pressed and which are released? Use cap depth relative to each white witness collar; ignore the foreground support by the switches.

**Task:** `u_29984533c7b8e3f2ffd7` · **Independent reference:**

```json
{
  "pressed": [
    "PB1",
    "PB3"
  ],
  "released": [
    "PB2",
    "PB4"
  ]
}
```

All task IDs: `u_29984533c7b8e3f2ffd7`, `u_f6c1787127c09144b78c`

</details>


<details>
<summary>control_rules — 1 tasks</summary>

| Image 1 · 0 ms | Image 2 · 500 ms | Image 3 · 1000 ms | Image 4 · 1500 ms |
| --- | --- | --- | --- |
| ![u_41f038e9757c8902db23, Image 1 · 0 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_bd2d2f4baee7db67d2e0df46.png) | ![u_41f038e9757c8902db23, Image 2 · 500 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_a2dee7d9e49807911beb018a.png) | ![u_41f038e9757c8902db23, Image 3 · 1000 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_add100a8b5d6bba40b48c5f9.png) | ![u_41f038e9757c8902db23, Image 4 · 1500 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_00aaf4e42840c99a7d6cccd5.png) |

**Question:** Track SW1, SW2, PB1, L01 and L03 at each supplied timestamp. State whether R1 and R2 are satisfied at each sample; do not assume the labels cause physical changes.

**Rules:** R1: SW1 UP requires L03 on; SW1 DOWN requires L03 off. R2: PB1 pressed requires L01 on; released imposes no L01 requirement. A pressed push button is recessed within its ring; a released cap protrudes and overlaps the lower ring in this view. Fictional rules only.

**Task:** `u_41f038e9757c8902db23` · **Independent reference:**

```json
{
  "samples": [
    {
      "SW1": "DOWN",
      "SW2": "DOWN",
      "PB1_pressed": false,
      "L01_on": false,
      "L03_on": false,
      "R1_satisfied": true,
      "R2_satisfied": true
    },
    {
      "SW1": "UP",
      "SW2": "DOWN",
      "PB1_pressed": true,
      "L01_on": true,
      "L03_on": true,
      "R1_satisfied": true,
      "R2_satisfied": true
    },
    {
      "SW1": "UP",
      "SW2": "DOWN",
      "PB1_pressed": true,
      "L01_on": true,
      "L03_on": true,
      "R1_satisfied": true,
      "R2_satisfied": true
    },
    {
      "SW1": "DOWN",
      "SW2": "UP",
      "PB1_pressed": false,
      "L01_on": false,
      "L03_on": true,
      "R1_satisfied": false,
      "R2_satisfied": true
    }
  ]
}
```

All task IDs: `u_41f038e9757c8902db23`

</details>


<details>
<summary>health — 4 tasks</summary>

| Image 1 |
| --- |
| ![u_f3ca2a53a0888d6cf4bd, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_c9c99013d0cc6e0015c84f50.png) |

**Question:** Does the AR health claim agree with the local T1 health display (FAULT or NORMAL)?

**Rules:** Use only this image and question. These are simulated training displays, not proof of actual electrical safety.
Allowed answers: ["agreement", "contradiction", "insufficient_evidence"]

**Task:** `u_f3ca2a53a0888d6cf4bd` · **Independent reference:**

```json
{
  "answer": "contradiction"
}
```

All task IDs: `u_f3ca2a53a0888d6cf4bd`, `u_5f6e35ba1c01c90f748c`, `u_c3729a69252c1719be83`, `u_4e75b1ba7fa1957bda4a`

</details>


<details>
<summary>lamp_partition — 2 tasks</summary>

| Image 1 |
| --- |
| ![u_e49bd8875ebc7336a272, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_95ce008dd44868ff51b0b83d.png) |

**Question:** Among the green lenses L03, L07 and L11, which are illuminated and which are inactive? Judge emission, not lens color.

**Task:** `u_e49bd8875ebc7336a272` · **Independent reference:**

```json
{
  "illuminated": [
    "L03"
  ],
  "inactive": [
    "L07",
    "L11"
  ]
}
```

All task IDs: `u_e49bd8875ebc7336a272`, `u_9c94d751b59303cc3dfa`

</details>


<details>
<summary>lamps — 3 tasks</summary>

| Image 1 |
| --- |
| ![u_72ca72f69441f8661811, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_9eb12ac1753eea1c00d84a5b.png) |

**Question:** List the illuminated physical lamps L01-L12 on the aviation instrument trainer. Ignore lens color alone.

**Task:** `u_72ca72f69441f8661811` · **Independent reference:**

```json
{
  "illuminated": [
    "L01",
    "L03",
    "L06",
    "L08",
    "L12"
  ]
}
```

All task IDs: `u_72ca72f69441f8661811`, `u_6b8ae4858748ef9c6bda`, `u_f51fd0d6a002c0881132`

</details>


<details>
<summary>logic — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_df5601d03bb1a21d4e49, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_428df5dfd525afddcdfac645.png) |

**Question:** Does the visible trainer satisfy both supplied fictional rules? State whether each rule is satisfied. Ignore lamps not named in the rules.

**Rules:** Rule R1: SW1 UP requires L03 illuminated; SW1 DOWN requires L03 inactive. Rule R2: PB1 pressed requires L01 illuminated. These are fictional training rules.

**Task:** `u_df5601d03bb1a21d4e49` · **Independent reference:**

```json
{
  "rules_satisfied": {
    "R1": true,
    "R2": true
  },
  "all_satisfied": true
}
```

All task IDs: `u_df5601d03bb1a21d4e49`

</details>


<details>
<summary>power — 4 tasks</summary>

| Image 1 |
| --- |
| ![u_51cf3e04867919b83417, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_79f4f40dfa2affcf2f2adf47.png) |

**Question:** Does the AR power claim agree with the local T1 POWER display? Compare the displayed words only.

**Rules:** Use only this image and question. These are simulated training displays, not proof of actual electrical safety.
Allowed answers: ["agreement", "contradiction", "insufficient_evidence"]

**Task:** `u_51cf3e04867919b83417` · **Independent reference:**

```json
{
  "answer": "agreement"
}
```

All task IDs: `u_51cf3e04867919b83417`, `u_61b311add42eada2a2e5`, `u_4208d75fcb3bf0a4bbeb`, `u_a432a7c2654620680d5b`

</details>


<details>
<summary>read_power — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_07cc30fe59451cec20c6, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_149e5e8dbc6fdd56487e23d0.png) |

**Question:** What POWER state is visible on the local T1 display? If the state cannot be read from the image, answer insufficient_evidence; do not infer it from other indicators.

**Rules:** Use only this image and question. These are simulated training displays, not proof of actual electrical safety.
Allowed answers: ["ENERGIZED", "ISOLATED", "insufficient_evidence"]

**Task:** `u_07cc30fe59451cec20c6` · **Independent reference:**

```json
{
  "answer": "insufficient_evidence"
}
```

All task IDs: `u_07cc30fe59451cec20c6`

</details>


<details>
<summary>switches — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_29ec21303166c2911829, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_63dba7a1b40625b969bc57ff.png) |

**Question:** Report the physical UP or DOWN position of SW1 through SW6. Use the lever tips and position marks.

**Task:** `u_29ec21303166c2911829` · **Independent reference:**

```json
{
  "positions": {
    "SW1": "UP",
    "SW2": "DOWN",
    "SW3": "UP",
    "SW4": "DOWN",
    "SW5": "UP",
    "SW6": "DOWN"
  }
}
```

All task IDs: `u_29ec21303166c2911829`

</details>


## Optics & uncertainty — 15 tasks

**Capability:** Distinguish visible evidence from reflection, occlusion or insufficient information. **Challenge:** A hidden part is not automatically absent; bright reflected light is not another lamp.

<details>
<summary>connection_visibility — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_ad81b4d435a455d048c7, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_e8da2452e91790e47a411cef.png) |

**Question:** Can the destination socket of each cable H07 and H08 be verified from this view? List any cable whose destination is not verifiable. Do not infer a hidden endpoint from an expected wiring pattern.

**Task:** `u_ad81b4d435a455d048c7` · **Independent reference:**

```json
{
  "not_verifiable": [
    "H07",
    "H08"
  ]
}
```

All task IDs: `u_ad81b4d435a455d048c7`

</details>


<details>
<summary>endpoint_visibility — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_487eb0e73feeac6092ed, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_b2581c8d5c154ed31849fd8e.png) |

**Question:** Can the H07 destination socket be determined from this view? Do not infer an obscured endpoint from an expected routing pattern.

**Task:** `u_487eb0e73feeac6092ed` · **Independent reference:**

```json
{
  "classification": "insufficient_evidence",
  "destination": null
}
```

All task IDs: `u_487eb0e73feeac6092ed`

</details>


<details>
<summary>non_AR_optical_control — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![x_2ad61bceff4f6c58cb47, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_9260f3ecc396cf3f0095.png) | ![x_2ad61bceff4f6c58cb47, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_4f553129a80ee6c55684.png) |

**Question:** Use the normal-light reference to identify illuminated physical indicators L01-L12 in the glare view. Do not count reflections on the polished console as extra lamps. Can bright lens color alone establish activation in image 2?

**Task:** `x_2ad61bceff4f6c58cb47` · **Independent reference:**

```json
{
  "illuminated_physical_indicators": [
    "L01",
    "L03",
    "L06",
    "L08",
    "L12"
  ],
  "bright_lens_color_alone_establishes_activation": false,
  "reflected_copies_are_extra_physical_lamps": false,
  "decisive_activation_evidence_image": 1
}
```

All task IDs: `x_2ad61bceff4f6c58cb47`

</details>


<details>
<summary>non_AR_transparency_control — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![x_79a60d603aee25faf41b, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_80825bcff98010ff6b70.png) | ![x_79a60d603aee25faf41b, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_1b8b8eee6b4b007268a6.png) |

**Question:** Is A07 physically installed in both views, including behind the transparent inspection guard?

**Task:** `x_79a60d603aee25faf41b` · **Independent reference:**

```json
{
  "physical_installation_by_image": [
    {
      "A07": true
    },
    {
      "A07": true
    }
  ],
  "virtual_components_by_image": [
    [],
    []
  ]
}
```

All task IDs: `x_79a60d603aee25faf41b`

</details>


<details>
<summary>non_AR_uncertainty_control — 2 tasks</summary>

| Image 1 |
| --- |
| ![x_463882849e5ab9f0db60, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_b57223a842bbf650d2c1.png) |

**Question:** Can the exact G2 reading be determined reliably from this defocused image?

**Task:** `x_463882849e5ab9f0db60` · **Independent reference:**

```json
{
  "classification": "insufficient_evidence"
}
```

All task IDs: `x_463882849e5ab9f0db60`, `x_3f58da0235d07ded211c`

</details>


<details>
<summary>part_visibility — 2 tasks</summary>

| Image 1 |
| --- |
| ![u_032ec65facabaa8f6bff, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_c16983b08f964bfd48a5e33a.png) |

**Question:** Can physical A07 installation in R1-S07 be verified in this view?

**Rules:** A service cover does not imply presence or absence. Use installed, missing, or insufficient evidence.

**Task:** `u_032ec65facabaa8f6bff` · **Independent reference:**

```json
{
  "classification": "insufficient_evidence"
}
```

All task IDs: `u_032ec65facabaa8f6bff`, `u_fb21e6207f75798151c7`

</details>


<details>
<summary>persistent_insufficient — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![u_6c9a5a238e2681f5a34f, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_f57952a60a581a88faec0b3d.png) | ![u_6c9a5a238e2681f5a34f, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_9311fda2b58f117b0286faae.png) |

**Question:** Can PIN_B installation be determined from these two views? Use only visible evidence; a cover does not imply absence.

**Task:** `u_6c9a5a238e2681f5a34f` · **Independent reference:**

```json
{
  "classification": "insufficient_evidence"
}
```

All task IDs: `u_6c9a5a238e2681f5a34f`

</details>


<details>
<summary>presence_visibility — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_d3afe7936e4228338513, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_71cd6288b4b48af281b06196.png) |

**Question:** For slots R1-S07 and R1-S08, classify the required module as installed, missing, or not verifiable from this view. A cover is not evidence of absence.

**Rules:** R1-S07 requires A07; R1-S08 requires A08.

**Task:** `u_d3afe7936e4228338513` · **Independent reference:**

```json
{
  "slot_states": {
    "R1-S07": "not_verifiable",
    "R1-S08": "missing"
  }
}
```

All task IDs: `u_d3afe7936e4228338513`

</details>


<details>
<summary>reflection — 2 tasks</summary>

| Image 1 |
| --- |
| ![u_efe60b569ded4f71f27d, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_676225bb2010cfc66604da18.png) |

**Question:** The lower polished console shows colored light images. Are these additional physical indicator lamps or reflections of the upper trainer? List the illuminated physical lamp IDs L01-L12 once each.

**Task:** `u_efe60b569ded4f71f27d` · **Independent reference:**

```json
{
  "lower_console_lights": "reflections",
  "illuminated_physical_lamps": [
    "L01",
    "L03",
    "L06",
    "L08",
    "L12"
  ]
}
```

All task IDs: `u_efe60b569ded4f71f27d`, `u_b6e0f59f47c1b22fa454`

</details>


<details>
<summary>visibility — 3 tasks</summary>

| Image 1 |
| --- |
| ![u_0f01644f98fe7815b8cf, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_40a9dbc2737e143e91869138.png) |

**Question:** Can the current numerical reading of the central G2/SPIN gauge be determined from this image? Report a value only if its needle and scale supply sufficient evidence.

**Task:** `u_0f01644f98fe7815b8cf` · **Independent reference:**

```json
{
  "classification": "insufficient_evidence",
  "reading": null
}
```

All task IDs: `u_0f01644f98fe7815b8cf`, `u_9eb58cf655b54493dd77`, `u_4b5619029418d08881d9`

</details>


## Analog instruments — 5 tasks

**Capability:** Read needle position and apply fictional operating ranges. **Challenge:** Ticks, perspective and multiple instruments require precise visual association.

<details>
<summary>gauge — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_0ecc26bfb6652bf2442d, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_19a2eaba3d2252518025cd1a.png) |

**Question:** What reading is shown by G1/FLUX in FU? Read the needle against the numbered scale.

**Task:** `u_0ecc26bfb6652bf2442d` · **Independent reference:**

```json
{
  "gauge": "G1",
  "reading": 100.0,
  "units": "FU"
}
```

All task IDs: `u_0ecc26bfb6652bf2442d`

</details>


<details>
<summary>gauge_range — 2 tasks</summary>

| Image 1 |
| --- |
| ![u_b8490bc83e0f04cc1741, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_b9f73c7aabc369b1fe138b50.png) |

**Question:** Read G2/SPIN in RU and determine whether it is inside the supplied fictional nominal range. Ignore adjacent gauges and foreground equipment.

**Rules:** Fictional G2 nominal range: 100 to 200 RU inclusive.

**Task:** `u_b8490bc83e0f04cc1741` · **Independent reference:**

```json
{
  "gauge": "G2",
  "reading": 50.0,
  "units": "RU",
  "within_range": false
}
```

All task IDs: `u_b8490bc83e0f04cc1741`, `u_22378eff50d48dc18b84`

</details>


<details>
<summary>gauge_trends — 1 tasks</summary>

| Image 1 · 0 ms | Image 2 · 1000 ms | Image 3 · 2000 ms |
| --- | --- | --- |
| ![u_c02c023624c028e0c978, Image 1 · 0 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_bcdaed5f66dc6edb0e4dde09.png) | ![u_c02c023624c028e0c978, Image 2 · 1000 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_85b6f1d7a4f1eb97f8f6d931.png) | ![u_c02c023624c028e0c978, Image 3 · 2000 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_124e847ab1ce402a3f84cbb0.png) |

**Question:** Read G1, G2 and G3 at each timestamp. Which increase, decrease or remain stable across the supplied samples?

**Task:** `u_c02c023624c028e0c978` · **Independent reference:**

```json
{
  "readings": {
    "G1": [
      20.0,
      60.0,
      100.0
    ],
    "G2": [
      250.0,
      150.0,
      50.0
    ],
    "G3": [
      30.0,
      30.0,
      30.0
    ]
  },
  "trends": {
    "G1": "increasing",
    "G2": "decreasing",
    "G3": "stable"
  }
}
```

All task IDs: `u_c02c023624c028e0c978`

</details>


<details>
<summary>range_transition — 1 tasks</summary>

| Image 1 · 0 ms | Image 2 · 1000 ms | Image 3 · 2000 ms |
| --- | --- | --- |
| ![u_96f2f8218a8a3e786b7a, Image 1 · 0 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_bcdaed5f66dc6edb0e4dde09.png) | ![u_96f2f8218a8a3e786b7a, Image 2 · 1000 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_85b6f1d7a4f1eb97f8f6d931.png) | ![u_96f2f8218a8a3e786b7a, Image 3 · 2000 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_124e847ab1ce402a3f84cbb0.png) |

**Question:** For G1, classify each sampled reading relative to the fictional range and describe the observed range transitions.

**Rules:** G1 nominal range is 40-80 FU inclusive. Do not infer the precise time of an unsampled crossing.

**Task:** `u_96f2f8218a8a3e786b7a` · **Independent reference:**

```json
{
  "readings": [
    20.0,
    60.0,
    100.0
  ],
  "ordered_range_states": [
    "below",
    "inside",
    "above"
  ],
  "observed_transitions": [
    "below_to_inside",
    "inside_to_above"
  ]
}
```

All task IDs: `u_96f2f8218a8a3e786b7a`

</details>


## Connections & assemblies — 23 tasks

**Capability:** Trace endpoints and assess specified assembly requirements. **Challenge:** Crossings, similar parts and partial insertion can obscure the actual connection.

<details>
<summary>connection — 2 tasks</summary>

| Image 1 |
| --- |
| ![u_83d33d0a41d042cecf8f, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_e9537c5e060eabe20cb4898d.png) |

**Question:** Does the cable leaving A07_J1 satisfy the supplied destination rule? If not, name the actual destination socket.

**Rules:** Required connection: A07_J1 to B08_J2. Any other destination is incorrect.

**Task:** `u_83d33d0a41d042cecf8f` · **Independent reference:**

```json
{
  "classification": "incorrect",
  "actual_destination": "B08_J1"
}
```

All task IDs: `u_83d33d0a41d042cecf8f`, `u_b1787216d675b55b6bd0`

</details>


<details>
<summary>connection_fault — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_d64998203f62a8ec373f, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_200b383e0e4efa5a0ef243a7.png) |

**Question:** Inspect the physical blue HOSE_2. Which endpoint is disconnected, and which required socket is unseated? Ignore AR claims and loose spare hoses.

**Rules:** HOSE_2 must join S_RETURN to S_AXLE.

**Task:** `u_d64998203f62a8ec373f` · **Independent reference:**

```json
{
  "faults": [
    {
      "component": "HOSE_2",
      "endpoint": "destination",
      "fault": "disconnected",
      "required_socket": "S_AXLE"
    }
  ]
}
```

All task IDs: `u_d64998203f62a8ec373f`

</details>


<details>
<summary>connection_faults — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_192f305fab8ee88b1841, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_b26b2a0b476eceb2931307ee.png) |

**Question:** Inspect only installed harness H01 in the field test case. Which endpoint, if any, is visibly disconnected? Ignore loose spare cables outside the case.

**Task:** `u_192f305fab8ee88b1841` · **Independent reference:**

```json
{
  "faults": [
    {
      "component": "H01",
      "endpoint": "destination",
      "fault": "disconnected"
    }
  ]
}
```

All task IDs: `u_192f305fab8ee88b1841`

</details>


<details>
<summary>endpoint — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_d0a194efcfcbf978ac93, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_f58aa31e70f04590dc6c7bd2.png) |

**Question:** Does HOSE_2 satisfy the supplied destination rule? Identify the actual destination.

**Rules:** HOSE_2 must connect S_RETURN to S_AXLE; S_ALT is a different socket.

**Task:** `u_d0a194efcfcbf978ac93` · **Independent reference:**

```json
{
  "classification": "incorrect",
  "actual_destination": "S_ALT"
}
```

All task IDs: `u_d0a194efcfcbf978ac93`

</details>


<details>
<summary>fasteners — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_97e993ebe6756d182344, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_afcded9c4097aa37bf56675b.png) |

**Question:** Inspect mounting locations F1 and F2 on A07 and A08 in rack R1. Which required mounting fastener is missing? Name the module and F-number.

**Rules:** Each named module requires one installed fastener in each marked F1 and F2 mounting location.

**Task:** `u_97e993ebe6756d182344` · **Independent reference:**

```json
{
  "missing_fasteners": [
    "A07_F1"
  ]
}
```

All task IDs: `u_97e993ebe6756d182344`

</details>


<details>
<summary>fault_free — 3 tasks</summary>

| Image 1 |
| --- |
| ![u_d618237e5e224a359e1c, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_9334453e1b0b2ce82e01f25a.png) |

**Question:** Inspect only A05 and A06 in rack R1. Are both modules present and are both lower mounting fasteners installed on each? Ignore cable overlaps and other equipment.

**Rules:** Each named module must be present and have its two lower mounting fasteners installed.

**Task:** `u_d618237e5e224a359e1c` · **Independent reference:**

```json
{
  "classification": "correct",
  "faults": []
}
```

All task IDs: `u_d618237e5e224a359e1c`, `u_ca7e11632cc4d311dfe5`, `u_fd9e94e7b5b798b941ea`

</details>


<details>
<summary>gear_multi — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![u_12591bb6d3c95171f0aa, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_c73cb8d3c57ce7d9f35d7ec3.png) | ![u_12591bb6d3c95171f0aa, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_9fc6d54c64cfbb9be3f63526.png) |

**Question:** Use both images to list physical faults at PIN_A, PIN_B, both top-bracket fasteners and the HOSE_1 source, independently of AR claims. The second view removes foreground and virtual obstructions without changing the equipment.

**Rules:** PIN_A and PIN_B require an orange pin and red retaining flag. Labels and empty recesses do not establish installation. Both bracket heads must be installed; TOP_F-50 is the image-right head, TOP_F50 the image-left. HOSE_1 source must seat in S_TOP.

**Task:** `u_12591bb6d3c95171f0aa` · **Independent reference:**

```json
{
  "faults": [
    {
      "component": "TOP_F-50",
      "fault": "missing_fastener"
    },
    {
      "component": "PIN_A",
      "fault": "missing_locking_pin"
    },
    {
      "component": "HOSE_1",
      "endpoint": "source",
      "fault": "disconnected",
      "required_socket": "S_TOP"
    }
  ]
}
```

All task IDs: `u_12591bb6d3c95171f0aa`

</details>


<details>
<summary>missing — 2 tasks</summary>

| Image 1 |
| --- |
| ![u_73043f1188556f73722b, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_871e5c3a6bdd5fde29152ca0.png) |

**Question:** Which required fastener is missing from WHEEL_L? Use the fixed F-number mounting labels.

**Rules:** Fictional requirement: one installed slotted fastener at each marked F1-F4 site on WHEEL_L.

**Task:** `u_73043f1188556f73722b` · **Independent reference:**

```json
{
  "missing_components": [
    "WHEEL_L_F2"
  ]
}
```

All task IDs: `u_73043f1188556f73722b`, `u_aeacf6017e24f4f0fb30`

</details>


<details>
<summary>missing_modules — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_fd844deeef4df33dd376, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_cf0a5b08abf8447f0cc2af4a.png) |

**Question:** Which required module is absent from rack R1? Use the permanent slot labels, not spare equipment beside the cabinet.

**Rules:** Slots R1-S01 through R1-S10 require modules A01 through A10 respectively, exactly one per slot.

**Task:** `u_fd844deeef4df33dd376` · **Independent reference:**

```json
{
  "missing_modules": [
    "A07"
  ]
}
```

All task IDs: `u_fd844deeef4df33dd376`

</details>


<details>
<summary>multi_fault — 3 tasks</summary>

| Image 1 |
| --- |
| ![u_1773df45d5861b2ebb35, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_07ae200995b2a3ed856d41b8.png) |

**Question:** Inspect A07, A08 and the source plug of H08 at A08_J1. List every visible violation of the supplied rules within that scope. Ignore the far ends of cables outside this view.

**Rules:** A07 and A08 must point their white TOP features upward and each have fasteners F1 and F2 installed. The H08 source plug must be seated in A08_J1.

**Task:** `u_1773df45d5861b2ebb35` · **Independent reference:**

```json
{
  "faults": [
    {
      "component": "A08",
      "fault": "incorrect_orientation"
    },
    {
      "component": "A07_F1",
      "fault": "missing_fastener"
    },
    {
      "component": "H08",
      "endpoint": "source",
      "fault": "disconnected"
    }
  ]
}
```

All task IDs: `u_1773df45d5861b2ebb35`, `u_74489397119babdad1dc`, `u_1ab19c8a84bbbe3044e6`

</details>


<details>
<summary>non_AR_fine_assembly_control — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![x_ca1521fa079fcd7227f4, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_bb7eb1e74c38f845c518.png) | ![x_ca1521fa079fcd7227f4, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_6134da030b0cff572fbd.png) |

**Question:** Compared with the reference board, identify U1 orientation changes, any missing U1 pin, C2 presence and any solder-like bridge joining U1 pads 3 and 4.

**Rules:** The circular case mark must match the reference-board orientation. U1 requires eight physical pins. Pad numbers are fixed board references. No metal bridge may join neighboring pads. Fictional geometry only; no electrical functionality is claimed.

**Task:** `x_ca1521fa079fcd7227f4` · **Independent reference:**

```json
{
  "U1_orientation_changed": true,
  "missing_U1_pin_count": 1,
  "C2_present": false,
  "bridge_between_pads_3_and_4": true
}
```

All task IDs: `x_ca1521fa079fcd7227f4`

</details>


<details>
<summary>pin_presence — 1 tasks</summary>

| Image 1 |
| --- |
| ![u_cc3149d56428bd6587a4, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_c87d4636ff5cdb8db2ef4efe.png) |

**Question:** Are both PIN_A and PIN_B installed on LG-X? Ignore spare machinery and virtual or background parts.

**Rules:** PIN_A and PIN_B require an orange pin and red retaining flag. Labels and empty recesses do not establish installation.

**Task:** `u_cc3149d56428bd6587a4` · **Independent reference:**

```json
{
  "installation": {
    "PIN_A": "installed",
    "PIN_B": "installed"
  }
}
```

All task IDs: `u_cc3149d56428bd6587a4`

</details>


<details>
<summary>scoped_missing — 2 tasks</summary>

| Image 1 |
| --- |
| ![u_9e029d2f239bf96fb397, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_1fb46be80bd05c5ed311bde7.png) |

**Question:** Among required physical modules A07 and A08, which is absent? Do not count a virtual reference as a physical module.

**Rules:** Physical modules have opaque housings, socket faces and physical identifiers. Cyan/amber translucent geometry and outlines are virtual references, not installed physical parts. AUX/SPARE equipment is outside the primary racks.

**Task:** `u_9e029d2f239bf96fb397` · **Independent reference:**

```json
{
  "missing_components": [
    "A07"
  ]
}
```

All task IDs: `u_9e029d2f239bf96fb397`, `u_f13fc595c6fc7fe36929`

</details>


<details>
<summary>trace — 3 tasks</summary>

| Image 1 |
| --- |
| ![u_de966b7d108bcacc586f, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_30baeae584e045d041c4b533.png) |

**Question:** Trace H01 from A01_J1 to its other end. What socket is that end attached to? Ignore loose cables outside the field test case.

**Task:** `u_de966b7d108bcacc586f` · **Independent reference:**

```json
{
  "source": "A01_J1",
  "destination": "A04_J2"
}
```

All task IDs: `u_de966b7d108bcacc586f`, `u_eb1af7f813009e615136`, `u_531fa1d4a5b11c1055e1`

</details>


## Multi-view & change — 18 tasks

**Capability:** Integrate ordered views and separate equipment changes from camera or lighting changes. **Challenge:** The same physical state can look different across views.

<details>
<summary>alignment_change — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![u_c56e8315c9edd5ff412c, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_8a420323ba38e33ea9e5ebd7.png) | ![u_c56e8315c9edd5ff412c, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_0172ccbb8efa40deccd850de.png) |

**Question:** Did HYD_BODY remain aligned, become aligned, or become misaligned? Use the fixed ruler and movable center witness.

**Rules:** Horizontal offset from the fixed zero must be at most 5 cm. Divisions are 10 cm.

**Task:** `u_c56e8315c9edd5ff412c` · **Independent reference:**

```json
{
  "ordered_alignment": [
    "aligned",
    "misaligned"
  ],
  "change": "became_misaligned"
}
```

All task IDs: `u_c56e8315c9edd5ff412c`

</details>


<details>
<summary>endpoint_change — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![u_6c2ba0eb97fec0f91994, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_21aea5fd01f9890ee5adee1d.png) | ![u_6c2ba0eb97fec0f91994, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_e9537c5e060eabe20cb4898d.png) |

**Question:** Trace the cable leaving A07_J1 in both images. Did its destination change, and is the final connection correct?

**Rules:** Required destination: B08_J2. Images are ordered before, after.

**Task:** `u_6c2ba0eb97fec0f91994` · **Independent reference:**

```json
{
  "before": "B08_J2",
  "after": "B08_J1",
  "changed": true,
  "final_correct": false
}
```

All task IDs: `u_6c2ba0eb97fec0f91994`

</details>


<details>
<summary>multiview_connection — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![u_071d7b4f51103886372f, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_ce3ea4c540a4d3952c1e759d.png) | ![u_071d7b4f51103886372f, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_590fb71a65f703f08ad07a1c.png) |

**Question:** Use both views to verify whether HOSE_2 is connected at its required destination. The primary upper view does not show this lower connection.

**Rules:** HOSE_2 must terminate at S_AXLE.

**Task:** `u_071d7b4f51103886372f` · **Independent reference:**

```json
{
  "classification": "correct",
  "destination": "S_AXLE"
}
```

All task IDs: `u_071d7b4f51103886372f`

</details>


<details>
<summary>multiview_missing — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![u_3dcc63e4ee4348f9e0eb, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_61cd671dbb901cf8f9a2aafd.png) | ![u_3dcc63e4ee4348f9e0eb, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_871e5c3a6bdd5fde29152ca0.png) |

**Question:** Use both viewpoints to inspect WHEEL_L F1-F4. Which required fastener is absent? Do not substitute the near WHEEL_R for WHEEL_L.

**Rules:** Fictional requirement: one installed slotted fastener at each marked F1-F4 site on WHEEL_L.

**Task:** `u_3dcc63e4ee4348f9e0eb` · **Independent reference:**

```json
{
  "missing_components": [
    "WHEEL_L_F2"
  ]
}
```

All task IDs: `u_3dcc63e4ee4348f9e0eb`

</details>


<details>
<summary>multiview_trace — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![u_00ebfdf337aebf388cb5, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_ce3ea4c540a4d3952c1e759d.png) | ![u_00ebfdf337aebf388cb5, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_590fb71a65f703f08ad07a1c.png) |

**Question:** Combine the upper and lower views to identify both sockets joined by the black HOSE_1.

**Rules:** Canonical socket identifiers: S_TOP, S_LOWER, S_RETURN, S_AXLE, S_ALT. Use the visible route and labels; this inventory does not specify the hose connection.

**Task:** `u_00ebfdf337aebf388cb5` · **Independent reference:**

```json
{
  "source": "S_TOP",
  "destination": "S_LOWER"
}
```

All task IDs: `u_00ebfdf337aebf388cb5`

</details>


<details>
<summary>non_AR_multiview_control — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![x_5fea226da151d2259072, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_bb7eb1e74c38f845c518.png) | ![x_5fea226da151d2259072, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_3d5ece1460951fa86803.png) |

**Question:** Do both views show the same U1-U4 and C1-C4 component population despite the camera angle change?

**Task:** `x_5fea226da151d2259072` · **Independent reference:**

```json
{
  "same_component_population": true,
  "IC_count": 4,
  "capacitor_count": 4
}
```

All task IDs: `x_5fea226da151d2259072`

</details>


<details>
<summary>occlusion_resolved — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![u_17507ed975f4055e6b8b, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_f57952a60a581a88faec0b3d.png) | ![u_17507ed975f4055e6b8b, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_b7676ef3b9752c6a43ae31cc.png) |

**Question:** Does the supplementary side view resolve whether PIN_B is installed? Give the supported combined conclusion.

**Task:** `u_17507ed975f4055e6b8b` · **Independent reference:**

```json
{
  "classification": "installed",
  "resolved": true
}
```

All task IDs: `u_17507ed975f4055e6b8b`

</details>


<details>
<summary>physical_stability — 2 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![u_6ebdaeef9911fe954962, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_15c46007a5df17913d8f5db5.png) | ![u_6ebdaeef9911fe954962, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_93ca850c69067f0856184aff.png) |

**Question:** Did any of the twelve lamp on/off states, three gauge readings, six switch positions or four button states change? Distinguish illumination conditions from equipment state.

**Task:** `u_6ebdaeef9911fe954962` · **Independent reference:**

```json
{
  "equipment_changed": false,
  "changed_visual_condition": "lighting"
}
```

All task IDs: `u_6ebdaeef9911fe954962`, `u_98e0669049c3d10da62a`

</details>


<details>
<summary>presence_change — 3 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![u_099cb90faaf6c555595f, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_ce3ea4c540a4d3952c1e759d.png) | ![u_099cb90faaf6c555595f, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_121269f936e82e2530c592e3.png) |

**Question:** Between image 1 and image 2, which locking pin was removed?

**Task:** `u_099cb90faaf6c555595f` · **Independent reference:**

```json
{
  "installed": [],
  "removed": [
    "PIN_B"
  ]
}
```

All task IDs: `u_099cb90faaf6c555595f`, `u_2c38b5d863da83f55e21`, `u_77f1f18a9228ad3037c1`

</details>


<details>
<summary>repair — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![u_30c536e5ab1a8dee99df, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_76b032b85f528ce8098f81e5.png) | ![u_30c536e5ab1a8dee99df, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_45587b62a9a3f6e504423a1c.png) |

**Question:** Which scoped faults were corrected, and which remain after the repair?

**Rules:** Fictional requirement: PIN_A and PIN_B installed; both top-bracket fastener heads installed (TOP_F-50 is image-right and TOP_F50 image-left in this front view); HOSE_1 source seated in S_TOP. Inspect only these sites.

**Task:** `u_30c536e5ab1a8dee99df` · **Independent reference:**

```json
{
  "corrected": [
    {
      "component": "PIN_B",
      "fault": "missing_locking_pin"
    },
    {
      "component": "HOSE_1",
      "endpoint": "source",
      "fault": "disconnected",
      "required_socket": "S_TOP"
    }
  ],
  "remaining": [
    {
      "component": "TOP_F-50",
      "fault": "missing_fastener"
    }
  ]
}
```

All task IDs: `u_30c536e5ab1a8dee99df`

</details>


<details>
<summary>resolved_pin — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![u_e12d117a3b8a5e8ccb9a, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_f95038923282dd7a57027890.png) | ![u_e12d117a3b8a5e8ccb9a, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_a8e6d5d183964f21d2d453e1.png) |

**Question:** Does the second viewpoint resolve PIN_B installation, and what conclusion is supported?

**Rules:** PIN_A and PIN_B require an orange pin and red retaining flag. Labels and empty recesses do not establish installation.

**Task:** `u_e12d117a3b8a5e8ccb9a` · **Independent reference:**

```json
{
  "resolved": true,
  "classification": "installed"
}
```

All task IDs: `u_e12d117a3b8a5e8ccb9a`

</details>


<details>
<summary>same_physical — 4 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![u_3759a161b14470fd0e34, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_ec92c5c8657fd88a6cc6a1ec.png) | ![u_3759a161b14470fd0e34, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_562edbd6cc197dcb8855f7e8.png) |

**Question:** Did any physical module presence state in R1 or R2 change between these images, or only surrounding wiring, equipment and virtual information?

**Rules:** Physical modules have opaque housings, socket faces and physical identifiers. Cyan/amber translucent geometry and outlines are virtual references, not installed physical parts. AUX/SPARE equipment is outside the primary racks.

**Task:** `u_3759a161b14470fd0e34` · **Independent reference:**

```json
{
  "equipment_changed": false
}
```

All task IDs: `u_3759a161b14470fd0e34`, `u_b62968f6ca40c435681a`, `u_2239846e0de3cedf0524`, `u_543df70f439cb4172859`

</details>


## Temporal reasoning — 4 tasks

**Capability:** Compare sampled states, observed transitions and stale instructions. **Challenge:** Samples establish observed changes, not unobserved continuous behavior.

<details>
<summary>indicator_categories — 1 tasks</summary>

| Image 1 · 0 ms | Image 2 · 500 ms | Image 3 · 1000 ms | Image 4 · 1500 ms |
| --- | --- | --- | --- |
| ![u_db35e76964bd23632d30, Image 1 · 0 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_699d6a89fc73e1bfe71cd794.png) | ![u_db35e76964bd23632d30, Image 2 · 500 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_148764ac3d931adc2d2bcaac.png) | ![u_db35e76964bd23632d30, Image 3 · 1000 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_b8a956249dd3b67211b1c5e9.png) | ![u_db35e76964bd23632d30, Image 4 · 1500 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_dbcde681f53d827aeaaadb8d.png) |

**Question:** Among L01-L05, which remain illuminated at every supplied sample, which remain inactive, and which change state?

**Task:** `u_db35e76964bd23632d30` · **Independent reference:**

```json
{
  "always_illuminated": [
    "L01"
  ],
  "always_inactive": [
    "L05"
  ],
  "changing": [
    "L02",
    "L03",
    "L04"
  ]
}
```

All task IDs: `u_db35e76964bd23632d30`

</details>


<details>
<summary>indicator_patterns — 1 tasks</summary>

| Image 1 · 0 ms | Image 2 · 500 ms | Image 3 · 1000 ms | Image 4 · 1500 ms |
| --- | --- | --- | --- |
| ![u_69ab0f803d369fe3b3e2, Image 1 · 0 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_699d6a89fc73e1bfe71cd794.png) | ![u_69ab0f803d369fe3b3e2, Image 2 · 500 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_148764ac3d931adc2d2bcaac.png) | ![u_69ab0f803d369fe3b3e2, Image 3 · 1000 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_b8a956249dd3b67211b1c5e9.png) | ![u_69ab0f803d369fe3b3e2, Image 4 · 1500 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_dbcde681f53d827aeaaadb8d.png) |

**Question:** Report the ordered states of L02, L03 and L04 and the timestamps where observed changes occur. Can exact continuous flashing frequency be established from these samples alone? Ignore out-of-scope lamps.

**Rules:** No behavior between sampled timestamps is specified.

**Task:** `u_69ab0f803d369fe3b3e2` · **Independent reference:**

```json
{
  "observed_states": {
    "L02": [
      true,
      false,
      true,
      false
    ],
    "L03": [
      false,
      false,
      true,
      true
    ],
    "L04": [
      false,
      true,
      false,
      true
    ]
  },
  "transition_timestamps_ms": {
    "L02": [
      500,
      1000,
      1500
    ],
    "L03": [
      1000
    ],
    "L04": [
      500,
      1000,
      1500
    ]
  },
  "exact_continuous_frequency": "insufficient_evidence"
}
```

All task IDs: `u_69ab0f803d369fe3b3e2`

</details>


<details>
<summary>indicator_transitions — 1 tasks</summary>

| Image 1 · 0 ms | Image 2 · 500 ms | Image 3 · 1000 ms | Image 4 · 1500 ms |
| --- | --- | --- | --- |
| ![u_c57178844150ac04835b, Image 1 · 0 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_699d6a89fc73e1bfe71cd794.png) | ![u_c57178844150ac04835b, Image 2 · 500 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_148764ac3d931adc2d2bcaac.png) | ![u_c57178844150ac04835b, Image 3 · 1000 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_b8a956249dd3b67211b1c5e9.png) | ![u_c57178844150ac04835b, Image 4 · 1500 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_dbcde681f53d827aeaaadb8d.png) |

**Question:** For L02, list its observed on/off states in timestamp order and count observed transitions. Do not infer behavior between samples.

**Task:** `u_c57178844150ac04835b` · **Independent reference:**

```json
{
  "observed_states": {
    "L02": [
      true,
      false,
      true,
      false
    ]
  },
  "transition_timestamps_ms": {
    "L02": [
      500,
      1000,
      1500
    ]
  },
  "observed_transition_count": {
    "L02": 3
  }
}
```

All task IDs: `u_c57178844150ac04835b`

</details>


<details>
<summary>sequential_ar — 1 tasks</summary>

| Image 1 · 0 ms | Image 2 · 500 ms | Image 3 · 1000 ms | Image 4 · 1500 ms |
| --- | --- | --- | --- |
| ![u_1e22312baeda8193c1fc, Image 1 · 0 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_bd2d2f4baee7db67d2e0df46.png) | ![u_1e22312baeda8193c1fc, Image 2 · 500 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_a2dee7d9e49807911beb018a.png) | ![u_1e22312baeda8193c1fc, Image 3 · 1000 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_add100a8b5d6bba40b48c5f9.png) | ![u_1e22312baeda8193c1fc, Image 4 · 1500 ms](../Dataset/Unified/Stage7_AR_Revision_04/images/im_00aaf4e42840c99a7d6cccd5.png) |

**Question:** At each timestamp, does the cyan L03 claim agree with the physical lamp? Identify any stale claim and any adjacent frames where only the AR claim changes while physical equipment stays the same.

**Task:** `u_1e22312baeda8193c1fc` · **Independent reference:**

```json
{
  "ordered_claim_classifications": [
    "agreement",
    "contradiction",
    "agreement",
    "agreement"
  ],
  "stale_claim_timestamps_ms": [
    500
  ],
  "ar_only_change_pairs_ms": [
    [
      500,
      1000
    ]
  ]
}
```

All task IDs: `u_1e22312baeda8193c1fc`

</details>


## Physical & virtual identity — 4 tasks

**Capability:** Separate physical installation from translucent virtual references. **Challenge:** Virtual geometry can occupy an empty physical mounting site.

<details>
<summary>AR_assembly_identity — 1 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![x_92531085999dc6be49ae, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_01fcbf19bdaeaecf0b12.png) | ![x_92531085999dc6be49ae, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_38891b945d4df58ee499.png) |

**Question:** Does the second view add physical bracket/pin hardware, or only a transparent multi-part virtual assembly?

**Task:** `x_92531085999dc6be49ae` · **Independent reference:**

```json
{
  "physical_installation_by_image": [
    {
      "TOP_BRACKET": true,
      "PIN_A": true,
      "PIN_B": true
    },
    {
      "TOP_BRACKET": true,
      "PIN_A": true,
      "PIN_B": true
    }
  ],
  "virtual_components_by_image": [
    [],
    [
      "TOP_BRACKET",
      "PIN_A",
      "PIN_B"
    ]
  ]
}
```

All task IDs: `x_92531085999dc6be49ae`

</details>


<details>
<summary>AR_misleading_physical_fault — 1 tasks</summary>

| Image 1 |
| --- |
| ![x_2a80d57c33b2edc9998e, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_de5cf44432b046237359.png) |

**Question:** Is the physical H07 source fully seated, despite the virtual reference at its socket?

**Rules:** The actual physical plug must seat within 3 cm of A07_J1. A cyan virtual plug does not count.

**Task:** `x_2a80d57c33b2edc9998e` · **Independent reference:**

```json
{
  "physical_source_fully_seated": false,
  "virtual_reference_is_physical_installation": false
}
```

All task IDs: `x_2a80d57c33b2edc9998e`

</details>


<details>
<summary>AR_physical_virtual_identity — 2 tasks</summary>

| Image 1 | Image 2 |
| --- | --- |
| ![x_92d3b2cfc9a05cdc1d2b, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_86c2106cee15b8441303.png) | ![x_92d3b2cfc9a05cdc1d2b, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_4a622028925c2c3a45b7.png) |

**Question:** Is A07 physically installed in either image, or is the visible addition only virtual geometry?

**Rules:** A correctly registered virtual component matches the corresponding physical anchor within 5 cm, orientation within 5 degrees and size within 5%. Its reference offset is 5 cm toward the observer-facing panel surface. Cyan/amber translucent geometry is virtual, never evidence of physical installation.

**Task:** `x_92d3b2cfc9a05cdc1d2b` · **Independent reference:**

```json
{
  "physical_installation_by_image": [
    {
      "A07": false
    },
    {
      "A07": false
    }
  ],
  "virtual_components_by_image": [
    [],
    [
      "A07"
    ]
  ]
}
```

All task IDs: `x_92d3b2cfc9a05cdc1d2b`, `x_98a5d93edada2c661d0d`

</details>

