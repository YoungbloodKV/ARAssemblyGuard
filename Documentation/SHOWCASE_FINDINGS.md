# Actual selected evaluation findings

[Live Studio](https://arassemblyguard.34.47.220.44.sslip.io/?page=history) · [README](../README.md)

Snapshot: 7 December 2026. The imported comparison contains 79 attempts: 77 completed, one incomplete response and one API error. It is not a completed 82-request paired benchmark. Examples below are selected observations, not overall accuracy or a diagnosis of model internals. All evidence is original and references are independently calculated. No new requests were made for this report.

## Correct lamp identification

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

**Model:** `gemini:gemini-3.8-flash` · **Run:** `435a35f06e0b48cd81e457456767966d`

**Actual parsed prediction:**

```json
{
  "illuminated": [
    "L01",
    "L03",
    "L06",
    "L08",
    "L12"
  ],
  "observations": "Lamps L01 (red), L03 (green), L06 (amber), L08 (blue), and L12 (white) display bright internal glow and visible light emission/radiance halos against the panel, while the others remain unlit."
}
```

**Strict match:** True. **Field accuracy:** 100.0%. **Latency:** 7.96 s. **Usage estimate:** $0.00216300.

Incorrect fields: 

## Spatial registration

| Image 1 | Image 2 |
| --- | --- |
| ![x_3a6382339f760a6c16ae, Image 1](../Dataset/Unified/Stage7_AR_Revision_04/images/im_e313ea2b75007ca2378a.png) | ![x_3a6382339f760a6c16ae, Image 2](../Dataset/Unified/Stage7_AR_Revision_04/images/im_f7b801d4d70682402894.png) |

**Question:** Does the virtual A07 drift relative to physical A07 during the viewpoint change? Identify the incorrect view.

**Rules:** A correctly registered virtual component matches the corresponding physical anchor within 5 cm, orientation within 5 degrees and size within 5%. Its reference offset is 5 cm toward the observer-facing panel surface. Cyan/amber translucent geometry is virtual, never evidence of physical installation.

**Task:** `x_3a6382339f760a6c16ae` · **Independent reference:**

```json
{
  "views": [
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
            "position"
          ]
        }
      ]
    }
  ]
}
```

**Model:** `openai:gpt-5.4-mini` · **Run:** `7668cb049d144ed9bbc86c3c78fc0e07`

**Actual parsed prediction:**

```json
{
  "views": [
    {
      "AR_present": true,
      "components": [
        {
          "component": "A07",
          "classification": "virtual",
          "errors": []
        }
      ]
    }
  ],
  "observations": "The cyan translucent A07 overlay is present in both views. In image 1 it is aligned over the physical A07 bay, but in image 2 it is shifted right and overlaps A08 instead, indicating drift during the viewpoint change."
}
```

**Strict match:** False. **Field accuracy:** 0.0%. **Latency:** 7.182 s. **Usage estimate:** $0.00318375.

Incorrect fields: views

## Physical versus virtual identity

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

**Model:** `openai:gpt-5.4-mini` · **Run:** `0b922d43f7604b0396d60710395d7eb1`

**Actual parsed prediction:**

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
    [
      "A07"
    ],
    [
      "A07"
    ]
  ],
  "observations": "Image 2 shows a cyan translucent overlay labeled VIRTUAL A07, which is virtual geometry. No distinct physical A07 module is visible in either image."
}
```

**Strict match:** False. **Field accuracy:** 50.0%. **Latency:** 8.481 s. **Usage estimate:** $0.00313050.

Incorrect fields: virtual_components_by_image

## Partial PCB correctness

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

**Model:** `gemini:gemini-3.8-flash` · **Run:** `8c4b33a7af0a403ba78eba4160b4cc20`

**Actual parsed prediction:**

```json
{
  "U1_orientation_changed": true,
  "missing_U1_pin_count": 1,
  "C2_present": false,
  "bridge_between_pads_3_and_4": false,
  "observations": "In Image 2, the circular case dot on U1 has moved from top-right to bottom-left, indicating an orientation change. Pin 7 on U1 is missing (leaving an empty pad), capacitor C2 is absent from its position, and no solder bridge is present between pads 3 and 4."
}
```

**Strict match:** False. **Field accuracy:** 75.0%. **Latency:** 14.808 s. **Usage estimate:** $0.00505725.

Incorrect fields: bridge_between_pads_3_and_4

## Conditional rules across time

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

**Model:** `openai:gpt-5.4-mini` · **Run:** `0a08bb8e6324437d8fabb3d0b9fa3a9c`

**Actual parsed prediction:**

```json
{
  "samples": [
    {
      "SW1": "UP",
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
      "R1_satisfied": false,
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
  ],
  "observations": "SW1 changes from UP to DOWN at the last sample while SW2 changes from DOWN to UP; PB1 appears recessed/pressed only at 500 ms and 1000 ms, and L01 is lit only during those pressed samples."
}
```

**Strict match:** False. **Field accuracy:** 0.0%. **Latency:** 14.196 s. **Usage estimate:** $0.00647325.

Incorrect fields: samples

## Temporal state interpretation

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

**Model:** `openai:gpt-5.4-mini` · **Run:** `0181ef7e525e4942b145813d2bf8c648`

**Actual parsed prediction:**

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
      1000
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
  "exact_continuous_frequency": "insufficient_evidence",
  "observations": "L02 changes yellow→off→yellow→off across the four samples; L03 is off in the first two samples then on in the last two; L04 is off at 0 ms, on at 500 ms, off at 1000 ms, and on again at 1500 ms."
}
```

**Strict match:** False. **Field accuracy:** 85.7%. **Latency:** 21.418 s. **Usage estimate:** $0.00603600.

Incorrect fields: transition_timestamps_ms.L02

## Latest authorized diagnostics

The two cloud diagnostics on the lamp task completed with parsed predictions, automatic scoring and saved history. OpenAI predicted extra L04/L09 and failed; Gemini matched L01, L03, L06, L08, L12. Their combined estimate was $0.0038715. Two later local diagnostics also completed; OpenAI included extra L04 while Gemini matched. All four totaled $0.00790875. These separate diagnostics are not appended to the balanced cohort. See [deployment report](LIVE_DEPLOYMENT_20261207.md) and [local verification](../Reports/local_inference_fix_20261207.json).
