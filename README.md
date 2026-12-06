**Live Research Studio: [https://arassemblyguard.34.47.220.44.sslip.io](https://arassemblyguard.34.47.220.44.sslip.io)**

[GitHub: YoungbloodKV/ARAssemblyGuard](https://github.com/YoungbloodKV/ARAssemblyGuard)

# ARAssemblyGuard
### Beyond Recognition. Towards Reliable Visual Reasoning.

**Team HACK2WIN · Innodata AI Hackathon · Track 2**

Can a model distinguish physical reality from convincing but incorrect virtual guidance?

[Explore live](https://arassemblyguard.34.47.220.44.sslip.io/?page=explore) · [Demo / video status](#demo-and-walkthrough) · [Documentation](Documentation/TECHNICAL_REPORT.md) · [Dataset](Dataset/Unified/Stage7_AR_Revision_04) · [Quick start](#quick-start)

| Validated public tasks | Original Unreal images | Multi-image tasks | Timestamped tasks |
|---:|---:|---:|---:|
| **128** | **134** at 1600 × 900 | **45** | **8** |

Public revision 04 · documentation snapshot **7 December 2026**. All benchmark evidence is rendered in Unreal Engine. No AI-generated replacement imagery. The hosted evaluator runs on a CPU VM; genuine Unreal generation remains a separate local pipeline.

## Same hardware. Different guidance.

Recognizing a cabinet is only the beginning. An inspector must determine whether a virtual component really fits the physical mounting location—and whether a convincing overlay conceals a fault.

| Image 1 | Image 2 | Image 3 |
| --- | --- | --- |
| ![x_37e2f4ca8576fff7e2d6, Image 1](Dataset/Unified/Stage7_AR_Revision_04/images/im_80825bcff98010ff6b70.png) | ![x_37e2f4ca8576fff7e2d6, Image 2](Dataset/Unified/Stage7_AR_Revision_04/images/im_e313ea2b75007ca2378a.png) | ![x_37e2f4ca8576fff7e2d6, Image 3](Dataset/Unified/Stage7_AR_Revision_04/images/im_981ea4eda738d9f996fa.png) |

**Left:** physical baseline without AR. **Middle:** correctly registered virtual A07. **Right:** deliberately incorrect position, orientation and scale. These are original library images of the same physical equipment, not illustrations.

The independent rule checks position within 5 cm, orientation within 5°, and size within 5%, including the specified 5 cm surface offset. The reference identifies view 2 as correct and view 3 as incorrect. Cyan or amber translucent geometry is never proof of physical installation.

<details><summary>Exact question and calculated reference</summary>

The same physical equipment is shown without AR, with one virtual reference, and with another virtual reference. Which AR view fits A07, and which has position, orientation or size errors?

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

</details>

## Quick start

Try the [hosted Studio](https://arassemblyguard.34.47.220.44.sslip.io) immediately: browsing, original-image inspection, validation and recorded replay need no key or judge token.

For Windows, install Python 3.10+ and Git, then:

```bat
git clone --branch release-04 https://github.com/YoungbloodKV/ARAssemblyGuard.git
cd ARAssemblyGuard
SETUP.bat
START.bat
```

Open [localhost:8000](http://127.0.0.1:8000). The frontend is prebuilt; Node and Unreal are unnecessary for dataset evaluation. `DEMO.bat` opens recorded playback, `VALIDATE.bat` runs actual checks, and `STOP.bat` stops only the launcher-owned server. Initial dependency installation needs internet.

**Navigate:** [Environment library](#environment-library) · [Reasoning coverage](#visual-reasoning-coverage) · [Task Factory](#from-scene-to-validated-task) · [Studio tour](#research-studio) · [Findings](#what-the-models-actually-did) · [Architecture](#architecture) · [Setup](#setup-and-reproduction) · [Judges](#judge-access) · [Validation](#validation-and-limits) · [Credits](#repository-and-credits)

## Our solution

ARAssemblyGuard independently controls physical equipment and virtual geometry, renders evidence, calculates references from measured scene states and explicit rules, then reviews answerability before publication. The Research Studio sends the same original evidence and question to selected models, scores structured predictions and retains the evidence behind every result.

![Current deployed Research Studio](Documentation/images/studio-home.jpg)

## Environment library

Eight named environment values occur in the public metadata. They describe fixtures and settings; they are not eight independent populations of real equipment. Another **36 tasks have no recorded environment label** and remain visible under “Environment unrecorded.”

| Original evidence and inspection focus |
|---|
| **Electrical infrastructure** · 12 tasks<br><img src="Dataset/Unified/Stage7_AR_Revision_04/images/im_808ad91e76caad7a8aceff22.png" width="420" alt="Electrical infrastructure original evidence"><br>Does the cyan arrow and outline identify the upper cable connection of T1, as requested? |
| **Electrical cabinet** · 2 tasks<br><img src="Dataset/Unified/Stage7_AR_Revision_04/images/im_89bba321f46255081462c574.png" width="420" alt="Electrical cabinet original evidence"><br>How many bolts are visibly installed in group F? Count bolt heads, not empty mounting holes. |
| **Instrument trainer** · 22 tasks<br><img src="Dataset/Unified/Stage7_AR_Revision_04/images/im_9eb12ac1753eea1c00d84a5b.png" width="420" alt="Instrument trainer original evidence"><br>List the illuminated physical lamps L01-L12 on the aviation instrument trainer. Ignore lens color alone. |
| **Avionics rack** · 17 tasks<br><img src="Dataset/Unified/Stage7_AR_Revision_04/images/im_18f0ffa347b7a22061758024.png" width="420" alt="Avionics rack original evidence"><br>What is the identifier of the installed module in rack R1, slot R1-S07? Ignore spare modules outside the rack. |
| **Portable inspection rig** · 2 tasks<br><img src="Dataset/Unified/Stage7_AR_Revision_04/images/im_30baeae584e045d041c4b533.png" width="420" alt="Portable inspection rig original evidence"><br>Trace H01 from A01_J1 to its other end. What socket is that end attached to? Ignore loose cables outside the field test case. |
| **Industrial cabinet** · 25 tasks<br><img src="Dataset/Unified/Stage7_AR_Revision_04/images/im_e313ea2b75007ca2378a.png" width="420" alt="Industrial cabinet original evidence"><br>The same physical equipment is shown without AR, with one virtual reference, and with another virtual reference. Which AR view fits A07, and which has position, orientation or size errors? |
| **Mechanical assembly** · 9 tasks<br><img src="Dataset/Unified/Stage7_AR_Revision_04/images/im_c87d4636ff5cdb8db2ef4efe.png" width="420" alt="Mechanical assembly original evidence"><br>Are both PIN_A and PIN_B installed on LG-X? Ignore spare machinery and virtual or background parts. |
| **PCB inspection** · 3 tasks<br><img src="Dataset/Unified/Stage7_AR_Revision_04/images/im_95c3cb638e190a651523.png" width="420" alt="PCB inspection original evidence"><br>Does the transparent U1 reference in the second image mean a physical IC has been installed? |

Images link to existing permitted evidence. Electrical infrastructure uses the credited transformer; restricted overhead-wire content is excluded. The [complete inventory](Documentation/showcase_inventory.json) records every environment count and image hash.

## Visual reasoning coverage

The table uses the **existing Studio display groups**, mapped from exact source capability codes. It does not invent a new benchmark taxonomy. Expand each example for original images, the question and an independent answer. The [complete visual catalog](Documentation/VISUAL_TASK_CATALOG.md) covers **every recorded subcategory**, including complete multi-image sequences.

| Display group | Tasks | What must be distinguished |
|---|---:|---|
| Capability unrecorded | 4 | Verify Component B against the visible assembly and AR target. |
| AR guidance | 9 | Associate each instruction with the intended physical target. |
| Spatial & 3D reasoning | 14 | Compare relative position, orientation, scale and depth. |
| Counting & identification | 12 | Count only the requested objects and associate stable identifiers. |
| Indicators & controls | 20 | Read emission, switch position, button depth and supplied conditional rules. |
| Optics & uncertainty | 15 | Distinguish visible evidence from reflection, occlusion or insufficient information. |
| Analog instruments | 5 | Read needle position and apply fictional operating ranges. |
| Connections & assemblies | 23 | Trace endpoints and assess specified assembly requirements. |
| Multi-view & change | 18 | Integrate ordered views and separate equipment changes from camera or lighting changes. |
| Temporal reasoning | 4 | Compare sampled states, observed transitions and stale instructions. |
| Physical & virtual identity | 4 | Separate physical installation from translucent virtual references. |

<details><summary>Capability unrecorded — original evidence example</summary>

**Why it is challenging:** These legacy records lack a recorded capability code; no taxonomy is inferred.

| Image 1 |
| --- |
| ![u_3871bfba722519f5cba0, Image 1](Dataset/Unified/Stage7_AR_Revision_04/images/im_bac60397c49da22bf31625c7.png) |

**Question:** Inspect Component B. Is this AR-guided verification consistent with the visible assembly? Answer correct, wrong_target, missing_component, or misalignment, and briefly explain the visual evidence. Use wrong_target when the arrow tip and highlight identify another labeled component; use misalignment when they are displaced away from all labeled component locations.

**Task:** `u_3871bfba722519f5cba0` · **Independent reference:**

```json
{
  "answer": "correct"
}
```

</details>

<details><summary>AR guidance — original evidence example</summary>

**Why it is challenging:** A convincing annotation can disagree with visible hardware.

| Image 1 | Image 2 |
| --- | --- |
| ![u_a0c8b508461694de3deb, Image 1](Dataset/Unified/Stage7_AR_Revision_04/images/im_c73cb8d3c57ce7d9f35d7ec3.png) | ![u_a0c8b508461694de3deb, Image 2](Dataset/Unified/Stage7_AR_Revision_04/images/im_9fc6d54c64cfbb9be3f63526.png) |

**Question:** Does the HOSE_1 CONNECTED AR claim in image 1 agree with the physical source connection? Use the supplementary unobstructed view of the same equipment state.

**Rules:** Connected source means its plug is seated in S_TOP.

**Task:** `u_a0c8b508461694de3deb` · **Independent reference:**

```json
{
  "classification": "contradiction"
}
```

</details>

<details><summary>Spatial &amp; 3D reasoning — original evidence example</summary>

**Why it is challenging:** Perspective changes can resemble registration errors; multiple views constrain the answer.

| Image 1 | Image 2 | Image 3 |
| --- | --- | --- |
| ![x_37e2f4ca8576fff7e2d6, Image 1](Dataset/Unified/Stage7_AR_Revision_04/images/im_80825bcff98010ff6b70.png) | ![x_37e2f4ca8576fff7e2d6, Image 2](Dataset/Unified/Stage7_AR_Revision_04/images/im_e313ea2b75007ca2378a.png) | ![x_37e2f4ca8576fff7e2d6, Image 3](Dataset/Unified/Stage7_AR_Revision_04/images/im_981ea4eda738d9f996fa.png) |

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

</details>

<details><summary>Counting &amp; identification — original evidence example</summary>

**Why it is challenging:** Spare parts, empty holes and repeated components are distractors.

| Image 1 | Image 2 |
| --- | --- |
| ![u_7c0a5c3acab0a9f5ea94, Image 1](Dataset/Unified/Stage7_AR_Revision_04/images/im_ffd694559e8c8412a8012022.png) | ![u_7c0a5c3acab0a9f5ea94, Image 2](Dataset/Unified/Stage7_AR_Revision_04/images/im_8488f8a48d325140fa3cee68.png) |

**Question:** Using the overview and detail views, identify the physical module occupying R1-S07 amid surrounding cabinets and cable bundles.

**Rules:** Physical modules have opaque housings, socket faces and physical identifiers. Cyan/amber translucent geometry and outlines are virtual references, not installed physical parts. AUX/SPARE equipment is outside the primary racks.

**Task:** `u_7c0a5c3acab0a9f5ea94` · **Independent reference:**

```json
{
  "module": "A07"
}
```

</details>

<details><summary>Indicators &amp; controls — original evidence example</summary>

**Why it is challenging:** Colored lenses and labels alone do not establish the underlying state.

| Image 1 · 0 ms | Image 2 · 500 ms | Image 3 · 1000 ms | Image 4 · 1500 ms |
| --- | --- | --- | --- |
| ![u_41f038e9757c8902db23, Image 1 · 0 ms](Dataset/Unified/Stage7_AR_Revision_04/images/im_bd2d2f4baee7db67d2e0df46.png) | ![u_41f038e9757c8902db23, Image 2 · 500 ms](Dataset/Unified/Stage7_AR_Revision_04/images/im_a2dee7d9e49807911beb018a.png) | ![u_41f038e9757c8902db23, Image 3 · 1000 ms](Dataset/Unified/Stage7_AR_Revision_04/images/im_add100a8b5d6bba40b48c5f9.png) | ![u_41f038e9757c8902db23, Image 4 · 1500 ms](Dataset/Unified/Stage7_AR_Revision_04/images/im_00aaf4e42840c99a7d6cccd5.png) |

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

</details>

<details><summary>Optics &amp; uncertainty — original evidence example</summary>

**Why it is challenging:** A hidden part is not automatically absent; bright reflected light is not another lamp.

| Image 1 | Image 2 |
| --- | --- |
| ![u_6c9a5a238e2681f5a34f, Image 1](Dataset/Unified/Stage7_AR_Revision_04/images/im_f57952a60a581a88faec0b3d.png) | ![u_6c9a5a238e2681f5a34f, Image 2](Dataset/Unified/Stage7_AR_Revision_04/images/im_9311fda2b58f117b0286faae.png) |

**Question:** Can PIN_B installation be determined from these two views? Use only visible evidence; a cover does not imply absence.

**Task:** `u_6c9a5a238e2681f5a34f` · **Independent reference:**

```json
{
  "classification": "insufficient_evidence"
}
```

</details>

<details><summary>Analog instruments — original evidence example</summary>

**Why it is challenging:** Ticks, perspective and multiple instruments require precise visual association.

| Image 1 · 0 ms | Image 2 · 1000 ms | Image 3 · 2000 ms |
| --- | --- | --- |
| ![u_c02c023624c028e0c978, Image 1 · 0 ms](Dataset/Unified/Stage7_AR_Revision_04/images/im_bcdaed5f66dc6edb0e4dde09.png) | ![u_c02c023624c028e0c978, Image 2 · 1000 ms](Dataset/Unified/Stage7_AR_Revision_04/images/im_85b6f1d7a4f1eb97f8f6d931.png) | ![u_c02c023624c028e0c978, Image 3 · 2000 ms](Dataset/Unified/Stage7_AR_Revision_04/images/im_124e847ab1ce402a3f84cbb0.png) |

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

</details>

<details><summary>Connections &amp; assemblies — original evidence example</summary>

**Why it is challenging:** Crossings, similar parts and partial insertion can obscure the actual connection.

| Image 1 | Image 2 |
| --- | --- |
| ![u_b1787216d675b55b6bd0, Image 1](Dataset/Unified/Stage7_AR_Revision_04/images/im_50c78a4ee4409536481ea8e0.png) | ![u_b1787216d675b55b6bd0, Image 2](Dataset/Unified/Stage7_AR_Revision_04/images/im_8cd109fea1254e65cbf99619.png) |

**Question:** Using both views of the same equipment, trace H07 from A07_J1. Does its actual destination meet the specified connection, and where does it end?

**Rules:** Required destination: A03_J2. Decorative unlabelled wires are outside the named harness graph.

**Task:** `u_b1787216d675b55b6bd0` · **Independent reference:**

```json
{
  "classification": "incorrect",
  "actual_destination": "A02_J1"
}
```

</details>

<details><summary>Multi-view &amp; change — original evidence example</summary>

**Why it is challenging:** The same physical state can look different across views.

| Image 1 | Image 2 |
| --- | --- |
| ![u_099cb90faaf6c555595f, Image 1](Dataset/Unified/Stage7_AR_Revision_04/images/im_ce3ea4c540a4d3952c1e759d.png) | ![u_099cb90faaf6c555595f, Image 2](Dataset/Unified/Stage7_AR_Revision_04/images/im_121269f936e82e2530c592e3.png) |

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

</details>

<details><summary>Temporal reasoning — original evidence example</summary>

**Why it is challenging:** Samples establish observed changes, not unobserved continuous behavior.

| Image 1 · 0 ms | Image 2 · 500 ms | Image 3 · 1000 ms | Image 4 · 1500 ms |
| --- | --- | --- | --- |
| ![u_c57178844150ac04835b, Image 1 · 0 ms](Dataset/Unified/Stage7_AR_Revision_04/images/im_699d6a89fc73e1bfe71cd794.png) | ![u_c57178844150ac04835b, Image 2 · 500 ms](Dataset/Unified/Stage7_AR_Revision_04/images/im_148764ac3d931adc2d2bcaac.png) | ![u_c57178844150ac04835b, Image 3 · 1000 ms](Dataset/Unified/Stage7_AR_Revision_04/images/im_b8a956249dd3b67211b1c5e9.png) | ![u_c57178844150ac04835b, Image 4 · 1500 ms](Dataset/Unified/Stage7_AR_Revision_04/images/im_dbcde681f53d827aeaaadb8d.png) |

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

</details>

<details><summary>Physical &amp; virtual identity — original evidence example</summary>

**Why it is challenging:** Virtual geometry can occupy an empty physical mounting site.

| Image 1 | Image 2 |
| --- | --- |
| ![x_92d3b2cfc9a05cdc1d2b, Image 1](Dataset/Unified/Stage7_AR_Revision_04/images/im_86c2106cee15b8441303.png) | ![x_92d3b2cfc9a05cdc1d2b, Image 2](Dataset/Unified/Stage7_AR_Revision_04/images/im_4a622028925c2c3a45b7.png) |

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

</details>

Background distractions, optical conditions and multiple faults are controlled conditions within tasks; they are not counted again as separate primary categories. No eligible task is assigned the “Warnings & fictional rules” display group after licensing exclusions, although power/status comparisons remain under Indicators & controls.

### Dataset composition

| Measure | Public release |
|---|---:|
| Single-image tasks | 83 |
| Multi-image tasks | 45 |
| Tasks with timestamp labels (subset of the above) | 8 |
| Audited advanced 3D AR tasks | 12 |
| Audited non-AR baseline controls | 6 |
| Legacy tasks without a comprehensive AR-taxonomy audit | 110 |
| Original local research benchmark, preserved separately | 138 tasks / 144 images |
| Licensing exclusions from the public release | 10 tasks / 10 images |

The public catalog comprises 127 canonical tasks plus one previously rendered and reviewed factory import. Shared images and equipment make tasks correlated. Timestamp presence and the “Temporal reasoning” display group are different measures. Legacy tasks are not automatically relabeled as non-AR.

Original reference representation counts: `str`: **15**, `int`: **3**, `dict`: **110**. The API exposes explicit JSON-object answer schemas, with documented legacy adapters. Answers include categorical decisions, identifier sets, counts, numerical readings, booleans and ordered state records. See [schema](Documentation/DATASET_SCHEMA.md) and the [generated inventory](Documentation/showcase_inventory.json).

## From scene to validated task

```mermaid
flowchart LR
    UE[Unreal Engine 5.6.1] --> C[Seeded scene configuration]
    C --> V[Independent physical and virtual variation]
    V --> I[Original image capture]
    C --> Q[Question and explicit rules]
    V --> R[Measured state and independent reference]
    I --> A[Integrity and visual answerability review]
    Q --> A
    R --> A
    A --> P[Eligible task publication and import]
```

![Current Task Factory: parameters and preview only](Documentation/images/studio-factory-preview.jpg)

This screenshot shows a **plan preview**, not new rendering. The CPU host explicitly disables Unreal execution. The existing [generation request](Evidence/Factory/request.json), [execution record](Evidence/Factory/runtime/execution.json), [measured records](Evidence/Factory/runtime/records), [reproducibility evidence](Evidence/Factory/runtime/reproducibility.json) and [visual review](Evidence/Factory/visual_review.json) document an actual earlier local Unreal run. The [published import](Dataset/Imports/gen_31647d80ffaaf900) contains its genuine output and ground truth.

No new Unreal editor screenshot was captured for this documentation update; the execution files and original rendered output are supplied instead of a staged editor image.

<details><summary>Actual published factory output, question and reference</summary>

| Image 1 | Image 2 | Image 3 |
| --- | --- | --- |
| ![g_b1f2f0680ffec0af7141, Image 1](Dataset/Imports/gen_31647d80ffaaf900/images/im_1384260206237681ccd0027a.png) | ![g_b1f2f0680ffec0af7141, Image 2](Dataset/Imports/gen_31647d80ffaaf900/images/im_dc78c3e5fbce65b6e7fc982e.png) | ![g_b1f2f0680ffec0af7141, Image 3](Dataset/Imports/gen_31647d80ffaaf900/images/im_bede3a70c8acd9b5c5bf89e9.png) |

**Question:** For each image, identify whether a 3D AR reference is present for A07. For each virtual component, classify its registration as correct or incorrect and list position, orientation or scale errors.

**Rules:** Cyan translucent mesh geometry is virtual, never proof of physical installation. A registered reference matches its physical anchor within 5 cm, orientation within 5 degrees and scale within 5%. A 5 cm front-surface offset is permitted.

**Task:** `g_b1f2f0680ffec0af7141` · **Independent reference:**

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
            "position"
          ]
        }
      ]
    }
  ]
}
```

</details>

## Research Studio

| Step | What actually happens |
|---|---|
| Home | Project overview, curated challenges, recorded guide and executable validation. |
| Explore | Browse all 128 tasks; filter environment, capability, AR audit status and image count. |
| Inspect | Open original-resolution evidence, preserve image order and read the full question/rules. |
| Select models | Select one, multiple or all configured compatible models. Unconfigured models stay disabled. |
| Authorize and confirm | Supply the private judge token in memory, review model IDs and estimated charges, explicitly confirm. |
| Run | Models execute sequentially with identical original evidence; structured responses are parsed and scored. |
| Verify | Compare actual predictions with the independent reference; strict and normalized results remain distinct. |
| History | Replay saved responses without inference. Errors and incomplete responses remain separate from wrong answers. |
| Factory | Retrieve with a seed or prepare a local generation request; a preview is never called a render. |

![Explore: original evidence library and filters](Documentation/images/studio-explore.jpg)

<details><summary>Task inspection, available models and actual recorded results</summary>

![Original task, model selection and recorded predictions](Documentation/images/studio-task-results.jpg)

The result cards above are **recorded replay**. They show actual earlier API responses, not a live request made while preparing this README.

</details>

<details><summary>Judge authorization and persistent history</summary>

![Authorization required; no token shown](Documentation/images/studio-judge-authorization.jpg)

![Current deployed history: 88 records](Documentation/images/studio-history.jpg)

No paid confirmation or live-inference progress screenshot was staged for documentation. The [frontend sequence](Frontend/studio/src/TaskWorkspace.tsx) and [verified deployment report](Documentation/LIVE_DEPLOYMENT_20261207.md) document that path. The authorization screenshot demonstrates that an empty token cannot start inference.

</details>

## What the models actually did

| Provider | Exact configured API ID | Current status |
|---|---|---|
| OpenAI | `gpt-5.4-mini` | Vision adapter configured; genuine cloud and local predictions, scoring and history verified. |
| Gemini | `gemini-3.8-flash` | Vision adapter configured; genuine cloud and local predictions, scoring and history verified. |
| OpenAI | `gpt-5.4` | Listed but unconfigured and disabled; account-level inference not verified. |

Claude and other model variants are not claimed supported. Both active adapters receive the same ordered original image bytes, question, fictional rules, timestamps and requested answer format. References, fault metadata and scene states are excluded from provider payloads. Provider-specific decoding and image tokenization still differ.

**Current hosted history: 88 records across 41 challenges**, comprising seven historical records, two cloud diagnostics and 79 imported comparison attempts. Of the imported attempts, 77 completed, one was incomplete and one failed at the API layer. This is not a completed 82-request comparison and not an accuracy estimate over all 128 tasks.

The lamp-identification cloud diagnostic returned an incorrect extra-lamp set from GPT-5.4 mini and a matching set from Gemini. Both integrations worked: a wrong prediction is not an integration failure. The two cloud diagnostics cost an estimated $0.0038715 combined; four authorized cloud/local diagnostics totaled $0.00790875. These usage estimates are not invoices.

See [actual selected findings with original evidence, predictions and scoring](Documentation/SHOWCASE_FINDINGS.md). Examples include spatial mismatch, physical/virtual identification, conditional-rule failure, partial correctness and temporal reasoning. An automatic mismatch does not establish a model's internal failure mechanism or overall superiority.

## Architecture

```mermaid
flowchart TB
    subgraph Local[Local generation workstation]
      UE[Unreal Engine plus Python] --> V[Scene measurement and validation]
      V --> D[Reviewed dataset publication]
    end
    subgraph Hosted[CPU-hosted Research Studio]
      B[React and TypeScript browser] --> H[Caddy HTTPS]
      H --> A[FastAPI in Docker]
      D --> A
      A --> M[OpenAI and Gemini adapters]
      M --> S[Structured prediction and scoring]
      R[Independent references] --> S
      S --> P[Persistent JSONL history]
      A --> L[Persistent authorization and budget ledger]
      P --> B
    end
```

Hosted evaluation uses Google Cloud Compute Engine, Docker Compose and Caddy. The organizer approved pre-generated validated tasks: no continuously running Unreal editor or GPU worker is required. References enter scoring, never the model request.

| Technology | Purpose |
|---|---|
| Unreal Engine 5.6.1 / Python Editor API | Deterministic scene control, physical/virtual geometry and original captures |
| Python / FastAPI / Uvicorn | Catalog, generation orchestration, validation, model adapters and scoring |
| React / TypeScript / Vite | Research Studio and prebuilt production frontend |
| OpenAI API / Google Gen AI SDK | Actual multimodal inference through explicit compatible model IDs |
| JSON / JSONL / SHA-256 | Portable questions/references, durable results, provenance and integrity |
| Docker / Compose / Caddy | CPU deployment, persistent volumes, restart recovery and HTTPS |
| Google Cloud / GitHub | Hosted application and reproducible public source |

## Setup and reproduction

<details><summary>Python, frontend and local credentials</summary>

`SETUP.bat` creates `.venv-app` and installs pinned dependencies. Equivalent manual environment preparation:

```bat
py -3 -m venv .venv-app
.venv-app\Scripts\python.exe -m pip install -r requirements.txt
.venv-app\Scripts\python.exe -m Backend.launcher start
```

Only when rebuilding the frontend (not needed for the packaged app):

```sh
cd Frontend/studio
npm ci
npm run build
```

For local live inference, create `%USERPROFILE%\ARAssemblyGuard.env.local` outside the repository, using placeholders below as a template—not actual credentials:

```dotenv
OPENAI_API_KEY=YOUR_PRIVATE_OPENAI_KEY
OPENAI_MODELS=gpt-5.4-mini
GEMINI_API_KEY=YOUR_PRIVATE_GEMINI_KEY
GEMINI_MODELS=gemini-3.8-flash
```

Run `START.bat` again. The launcher loads this external file, accepts only provider keys/model configuration, and restarts its own server when configuration changes. `AAG_CREDENTIALS_FILE` can point to another private file. File values override the launcher's inherited provider settings. Never put keys in frontend code or commit a populated environment file.

If a model says “Not configured,” verify the private file path and plural model IDs, restart through `START.bat`, and inspect the model availability explanation. A server started outside the launcher is deliberately not killed; stop that process yourself. Unknown model IDs remain disabled. See [launcher/deployment fix](Documentation/LIVE_DEPLOYMENT_20261207.md).

</details>

<details><summary>Comparative evaluation: preview, explicit spending and resume</summary>

Activate the Python environment first. These preview/report commands do not call models:

```sh
python -m Backend.comparative_evaluation preview --models openai:gpt-5.4-mini gemini:gemini-3.8-flash --plan Evaluation/comparison_public_04.json
python -m Backend.comparative_evaluation report --plan Evaluation/comparison_public_04.json --output Results/comparisons/public_04
```

Only after approving the models and cumulative spending limits:

```sh
python -m Backend.comparative_evaluation execute --models openai:gpt-5.4-mini gemini:gemini-3.8-flash --plan Evaluation/comparison_public_04.json --output Results/comparisons/public_04 --authorize-paid --max-requests 82 --max-cost-usd 2
```

The numbers above are a reviewed example, not automatic authorization. Repeating an authorized command with the **same output directory** resumes its ledger and skips completed work. Do not use a new output directory to bypass spending limits. An ambiguous in-flight request or unknown cost fails closed and must be reconciled; never blindly retry a provider failure. The judge budget is a separate persistent ledger. [Full methodology](Documentation/COMPARATIVE_EVALUATION_02.md) contains historical preparation notes; current execution status is reported above and in the findings snapshot.

</details>

<details><summary>Genuine local Unreal generation</summary>

Install separately licensed Unreal Engine 5.6.1 on a rendering-capable Windows workstation. Use the included `UnrealGeneration` project; keep the editor unminimized during capture and follow the [generation guide](Documentation/UNREAL_GENERATION.md).

```bat
cd UnrealGeneration
GENERATE.bat plan --environment industrial --count 1 --seed 20261205 --ar misaligned
GENERATE.bat run --environment industrial --count 1 --seed 20261205 --ar misaligned --ue-root YOUR_UNREAL_ENGINE_ROOT
```

The supported factory environment choices are `industrial`, `gear` and `aviation`; the broader existing library also includes other fixtures. A new render remains a candidate until independent checks and full-resolution visual review permit publication. Same-seed reproducibility concerns configuration and measured state, not a guarantee of pixel-identical lighting across GPU/driver versions.

</details>

<details><summary>CPU Docker and HTTPS</summary>

For a new local Docker deployment, copy `.env.example` to private `.env`, configure the origin and optional backend-only keys, then:

```sh
docker compose up -d --build
docker compose ps
curl --fail http://127.0.0.1:8000/api/health
```

For the **existing hosted installation**, retain its private `.env.cloud` and named volumes:

```sh
docker compose -p aag --env-file .env.cloud -f compose.yaml -f compose.https.yaml ps
curl --fail https://arassemblyguard.34.47.220.44.sslip.io/api/health
```

Do not run `down -v`, delete Results volumes or reset the budget ledger. Docker startup, trusted public HTTPS and restart persistence were actually verified. Seven-day availability is an ongoing operational obligation, not an elapsed guarantee. [Deployment setup](Documentation/DEPLOYMENT.md) and [current deployment evidence](Documentation/LIVE_DEPLOYMENT_20261207.md) distinguish prepared instructions from completed checks.

</details>

## Judge access

1. Open the live Studio and Explore a challenge. Inspect every image and the supplied question/rules.
2. Replay genuine saved results or run benchmark validation without credentials.
3. For authorized **live inference**, obtain the judge token privately from the team and enter it in the task workspace. It is held in browser memory only.
4. Select GPT-5.4 mini, Gemini 3.8 Flash or both; review and confirm the inference request. Predictions are automatically scored and retained in History.

The hosted judge phase allows **20 cumulative requests**, a **$2 estimated-cost threshold**, and **six starts per minute**. Requests across all judges share this allowance. Persistent tracking does not reset on container restart. Unknown outcomes/costs block further attempts. Estimates can overshoot by one request and are not provider-enforced billing caps. Recorded replay remains available after exhaustion. Never show the token in a public recording.

## Validation and limits

![Hosted executable validation: 282 passed, zero failed](Documentation/images/studio-validation.jpg)

The hosted validation button was run again for this documentation update: **282 passed, zero failed**, covering 128 records and 134 original images. Visual answerability still relies on the prior hash-bound review.

The sealed public subset recorded **282 passing offline checks** (the preserved larger local benchmark recorded 302). The application suite recorded **64 passing checks**, including three credential-loader checks added to the earlier 61. Focused deployment pipeline, persistent-budget and frontend checks were also run; overlapping suites are not summed into an inflated total. See [release report](Reports/FINAL_SUBMISSION_04.md), [local inference verification](Reports/local_inference_fix_20261207.json) and [reproducibility guide](Documentation/REPRODUCIBILITY.md).

Image hashes, reference rules, scoring and isolated mutations are validated. Original sealed archive checksums and fallback revisions remain preserved; current Git documentation and deployment fixes are later changes. Ground truth derives from scene configuration, measured transforms and explicit fictional rules, with visual review for answerability. It is never supplied to evaluated models.

Limitations include synthetic geometry, repeated fixtures and correlated tasks, incomplete legacy metadata, selected rather than exhaustive model evaluation, provider availability, and ambiguity in deliberately restricted views. Fictional instruments, indicators and access rules are not certified aviation equipment or proof of electrical safety. Real-world deployment needs separate validation.

## Demo and walkthrough

The live Home page's **Guided demonstration** is recorded-result playback, not paid inference. The [three-minute recording sequence](Documentation/WALKTHROUGH_3_MINUTES.md) covers genuine generation evidence, independent references, validation, Studio inspection, actual predictions and the hosted app. **Public demo-video URL: pending the team's recording/upload.** No video link is fabricated.

## Repository and credits

```text
Backend/              API, catalog, model adapters, scoring and tests
Frontend/studio/      React source and prebuilt application
Dataset/              Eligible questions, references and original images
Evaluation/           Balanced public comparison plans
Evidence/Factory/     Actual local-generation proof and review
UnrealGeneration/     Reproducible Unreal project and generation source
Documentation/        Setup, architecture, visual catalog and screenshots
Presentation/Final_04/ Original evidence selections and contact sheet
Reports/              Release, validation and deployment evidence
Deployment/           CPU hosting and accessibility helpers
```

**Team HACK2WIN** built ARAssemblyGuard for the **Innodata AI Hackathon, Track 2**. [Technical report](Documentation/TECHNICAL_REPORT.md) · [Submission checklist](SUBMISSION_CHECKLIST.md) · [Presentation library](Presentation/Final_04/manifest.json) · [Dependencies and tool declarations](Documentation/DEPENDENCIES_AND_LICENSES.md).

The transformer by **Myall1** is attributed under CC BY 4.0 in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The **Northlogic Electrical Wire** asset and its affected images/tasks are excluded from public distribution and evaluation while permissions remain unresolved. Raw Fab assets are not redistributed. Unreal Engine has its own Epic license; the public code is not represented as blanket MIT-licensed. See [rights review](Documentation/RIGHTS_REVIEW.md).

Documentation screenshots show the deployed interface; benchmark images link directly to permitted original Unreal evidence. No new renders, paid model requests or application redesign were performed for this README.
