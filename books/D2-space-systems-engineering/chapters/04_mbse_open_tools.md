# Chapter 4 — Model-Based Systems Engineering with Open Tools

> **Recommended background.** *Concurrent Spacecraft Design* (D1), Chapter 6 (function trees) and Chapter 8 (the N² matrix and budgets), and the SpaceCDF exchange features described in D1's tool appendix. NASA-HDBK-1009A, *NASA Systems Modeling Handbook for Systems Engineering*, §§4–7; OMG's SysML v2 specification and the SysML v2 Pilot Implementation documentation; Voirin, Bonnet and Exertier, *An Introduction to Arcadia* (2015). Chapter 2 of this book (the EOSAT-1 requirement set) is used throughout.

*EOSAT-1, Monday 15 July 2024: preliminary design review, afternoon session.* The board's systems reviewer has a question that the morning's slides did not answer: if the imager's mass grows by 200 g, which budgets, requirements and interfaces change, and who will find out? The system engineer opens three files. The requirement set in YAML gives the requirements that descend from the imager. The configuration file tree gives the masses and powers that the budgets are computed from. And an eighty-line text file in SysML v2 gives the product tree, the five-volt interface between the power conditioning unit and the imager, the mass and power roll-ups and two requirement constraints, from which the answer comes out in one evaluation: the wet mass rises from 12.40 to 12.60 kg, the launch mass requirement SR-MASS-001 fails by more than it already does, the power ratio is untouched.

This chapter is about the third file and the tools that read it. It explains what a system model holds that a set of documents does not, and what managing one involves; introduces SysML v2, the modelling language OMG adopted in 2025, and writes EOSAT-1's product tree, interfaces, requirements and roll-ups in its textual notation; introduces the Arcadia method and its open tool, Eclipse Capella, and describes EOSAT-1 in its perspectives; audits what survives when requirements and models are exchanged between SpaceCDF, Capella, SysML v2, ReqIF and the ECSS data exchange model; and closes with the question every small team asks, whether modelling pays for itself.

## Learning objectives

By the end of this chapter, you will be able to:

1. Explain what a system model holds that a document set does not, and describe the model management that NASA-HDBK-1009A asks for.
2. Write a SysML v2 textual model of a spacecraft's product tree, interfaces, requirements and a mass and power roll-up, check it, and load it into the pilot implementation's Jupyter kernel.
3. Describe the same system along the Arcadia perspectives in Capella, and compare the two approaches.
4. Exchange data between SpaceCDF, Capella, SysML v2, ReqIF and ECSS-E-TM-10-25, and state what each exchange loses.

---

## 4.1 Why model

### 4.1.1 Documents, models and the authoritative source of truth

A document states facts in sentences and tables. A model holds elements (parts, functions, requirements, interfaces) and the relationships between them, each element defined once and referred to wherever it is needed. The difference shows when something changes. In a document set the imager's mass appears in the mass budget, the design definition file, the thermal model description, the launch interface control document and the cost model, and a change has to be made in each, by people who know where to look. In a model the mass is an attribute of one element, the budgets are expressions over the elements, the interface refers to the element, and the change is made once. What the model adds is the ability to *ask*: which requirements does this element satisfy, which interfaces does it terminate, what is the total, does the constraint still hold.

EOSAT-1 already has models, though they are not usually called that. The simulator configuration in `sim/configs/eosat1/` is a model of the as-built spacecraft: the simulator, the planner and the mission control system all read their values from it, and its consistency gates (`tests/test_content/test_sim_consistency.py`) are queries that fail when two files disagree. The requirement set of Chapter 2 is a model of the requirements, with parent links that a script can follow. What neither holds is the architecture: the decomposition of the spacecraft into parts, the ports and interfaces between them, the allocation of functions to parts, and the expressions that turn part attributes into system budgets. A system model, in the sense of model-based systems engineering (MBSE), holds exactly these.

The phrase "authoritative source of truth" names the rule that makes this work: each fact has exactly one place where it is defined, and every other appearance is a derived view. The EOSAT-1 configuration gives an example of what happens without the rule, and of a model surfacing it. The payload file defines the image size as a free parameter, `image_size_mb: 4.0`, while the focal-plane geometry in the same file (8192 pixels, four bands, 12 bits, 2048 lines) implies a raw frame of 100.7 MB. The file's own comments record the gap as a deliberate teaching abstraction. In a system model where the image product is an item whose size is computed from the focal plane's attributes, the mismatch would be a failed constraint from the day the geometry changed; Chapter 2 raised it as finding D2-DR-01.

### 4.1.2 Model scope, fidelity and management (NASA-HDBK-1009A)

NASA's systems modelling handbook, NASA-HDBK-1009A of March 2025, establishes how system modelling with SysML can be integrated with the NPR 7123.1 processes. It covers the work products of four of them, stakeholder expectations definition, technical requirements definition, product verification and product validation, and adds two model-specific steps to the systems engineering engine: model planning, inside the technical planning process, and setting up the model, at the start of the system design processes [NASA-HDBK-1009].

*[Source: NASA-HDBK-1009A, scope and §4.3]*

**Model planning** produces a modelling plan, which the handbook defines as a technical plan that is a subset of the SEMP. It lists the project products the models will support, the modelling resources, roles and responsibilities, the tools, the modelling conventions, how the models are accessed, and how they are managed; it is written early and updated as the project matures [NASA-HDBK-1009]. **Setting up the model** establishes naming conventions for elements and packages, the modelling standards and profiles, and the package structure, which should reflect the system hierarchy. The handbook then defines a **metamodel**, the set of element types and relationships the project's model will use (requirements, blocks, activities, refines, derives, satisfies, verifies), and organises its diagrams in a grid that sets the technical processes against four modelling pillars: requirements, behaviour, structure and parametrics [NASA-HDBK-1009]. The 2025 edition is written against SysML 1.7, with a companion model for a commercial tool; it states that the metamodel will be updated for SysML 2.0.

*[Source: NASA-HDBK-1009A, §§4.3.3, 5, 6 and 7]*

For a small project, two decisions in the modelling plan outweigh the rest. One is **scope**: which questions the model must answer. EOSAT-1's model answers four: what parts the spacecraft has, what each weighs and draws, which parts are connected by which interfaces, and whether the system requirements on mass and power hold. It does not model behaviour, thermal physics or orbit dynamics, which live in the simulator and the analysis scripts. The other is **fidelity**: how much detail each element carries. A model at the level of the ten thermal nodes of `tcs.yaml` can answer the PDR reviewer's question about the imager mass; a model at the level of every bracket and connector cannot be kept current by a team of a dozen people. The useful rule is to model at the level at which decisions are made at the next review, and no deeper.

**Model management** is configuration management applied to the model: the model is a configuration item, its versions are tagged with the baselines, changes to it go through the same change process as changes to requirements (Chapter 6), and its provenance is recorded. A textual model has an advantage here: it is a text file, so the same Git tools that manage the requirement YAML and the configuration manage the model, and a reviewer can read the difference between two versions line by line.

---

## 4.2 SysML v2

### 4.2.1 KerML and SysML v2: parts, ports, connections, requirements, constraints

On 21 July 2025 the Object Management Group announced the final adoption of three specifications: the Systems Modeling Language (SysML) version 2.0, the Kernel Modeling Language (KerML) version 1.0, which provides the semantic and syntactic foundation for SysML v2, and the Systems Modeling Application Programming Interface and Services version 1.0, which lets SysML v2 models interoperate with other models and tools [OMG-SYSML2]. SysML v2 replaces the SysML 1.x metamodel with a new one built on KerML, and adds a textual notation alongside the graphical one and a standard API.

*[Source: OMG press release, 21 July 2025]*

A few concepts carry most of a spacecraft model.

- **Definitions and usages.** A `part def` defines a kind of thing (a unit, a spacecraft); a `part` is a usage of a definition in a particular context (the imager of EOSAT-1). The same pattern holds for attributes, ports, interfaces, actions, requirements and constraints: `port def` and `port`, `requirement def` and `requirement`. Definitions are reused; usages make up the specific system.
- **Attributes** hold values, typed by quantities from the standard library: `MassValue`, `PowerValue` and `ElectricPotentialValue` from the ISQ package, with units such as `[kg]`, `[W]` and `[V]` from the SI package.
- **Redefinition.** A usage typed by a definition inherits its features and can redefine them; `:>> mass = 1.10 [kg];` is shorthand for redefining the inherited `mass` attribute with a value.
- **Ports and interfaces.** A `port def` declares what crosses a boundary, with directions (`in`, `out`); `~` denotes the conjugate port, with the directions reversed. An `interface def` declares the ends of a connection, and an `interface` usage connects two ports.
- **Requirements and constraints.** A `requirement def` has a `doc` text, a `subject` (the thing the requirement is about) and `require constraint` expressions that must hold. A `satisfy` relationship binds a requirement usage to the part that is meant to meet it.

SysML v2 also has actions, states, item flows, analysis cases and verification cases; EOSAT-1's model uses none of them, in keeping with its scope.

### 4.2.2 The pilot implementation and Jupyter kernel

The SysML v2 Pilot Implementation is the open-source reference implementation maintained by the Systems Modeling community. It provides an Eclipse-based editor and a Jupyter kernel in which textual models are parsed against the standard library and can be visualised; the release used for this chapter is 2026-09.1 of October 2026, distributed under the Eclipse Public Licence since April 2026 [SYSML2-PILOT]. The kernel is the easiest entry point for a student: after installing it from the release package, a notebook cell containing a `package` is parsed when the cell runs, errors are reported against line numbers, and the parsed elements can be listed or drawn.

*[Source: SysML v2 Pilot Implementation, releases page]*

The listing in §4.2.3 is written for that kernel and uses a small subset of the language: part and port definitions, conjugate ports, interface definitions, attribute redefinition with units, requirement definitions with subjects and constraints, and satisfy relationships. The volume's analysis script `analysis/ch04_sysml_rollup.py` checks the listing's numbers independently of any SysML tool, by parsing the text with regular expressions and comparing every value with the configuration. Running the listing in the kernel, and extending it, is Problem 4.1.

### 4.2.3 EOSAT-1 in SysML v2: product tree, interfaces, requirement checks, roll-ups

The model below holds EOSAT-1's product tree at the level of the thermal network nodes of `tcs.yaml`, with each part's current best estimate of mass and its orbit-average power in nominal imaging, the five-volt supply interface between the power conditioning unit and the imager, the mass and power roll-ups, and the two system requirements on launch mass and power ratio.

```sysml
package EOSAT1 {
    private import ISQ::*;
    private import SI::*;

    // ---- definitions -------------------------------------------------
    part def Unit {
        attribute mass : MassValue;          // current best estimate
        attribute power : PowerValue;        // orbit average, nominal imaging
    }
    port def PowerOut {
        out attribute voltage : ElectricPotentialValue;
        out attribute maxPower : PowerValue;
    }
    interface def RegulatedSupply {
        end supplier : PowerOut;
        end consumer : ~PowerOut;
    }
    part def Spacecraft {
        attribute dryMass : MassValue;
        attribute propellant : MassValue;
        attribute wetMass : MassValue;
        attribute load : PowerValue;
        attribute generation : PowerValue;   // EOL, worst beta
    }

    // ---- requirements ------------------------------------------------
    requirement def <'SR-MASS-001'> LaunchMass {
        doc /* The spacecraft wet mass at launch shall not exceed the launch allocation. */
        subject sc : Spacecraft;
        attribute allocation : MassValue;
        require constraint { sc.wetMass <= allocation }
    }
    requirement def <'SR-PWR-001'> PowerRatio {
        doc /* EOL orbit-average generation at worst beta shall be at least
               1.10 times the orbit-average load in nominal imaging. */
        subject sc : Spacecraft;
        require constraint { sc.generation >= 1.10 * sc.load }
    }

    // ---- the product tree with CBE values ------------------------------
    part eosat1 : Spacecraft {
        part structure   : Unit { :>> mass = 3.20 [kg]; :>> power = 0.0 [W]; }
        part panels      : Unit { :>> mass = 1.49 [kg]; :>> power = 0.0 [W]; }
        part wings       : Unit { :>> mass = 2.14 [kg]; :>> power = 0.0 [W]; }
        part battery     : Unit { :>> mass = 0.60 [kg]; :>> power = 0.0 [W]; }
        part pcdu        : Unit {
            doc /* power conditioning; no thermal node, mass held in 'unallocated' (X-01) */
            :>> mass = 0.0 [kg]; :>> power = 0.0 [W];
            port rail5V : PowerOut { :>> voltage = 5.0 [V]; :>> maxPower = 5.5 [W]; }
        }
        part obc         : Unit { :>> mass = 0.35 [kg]; :>> power = 6.00 [W]; }
        part ttc         : Unit { :>> mass = 0.30 [kg]; :>> power = 5.10 [W]; }
        part payload     : Unit { :>> mass = 1.10 [kg]; :>> power = 6.01 [W];
            port supply : ~PowerOut;
        }
        part aocs        : Unit { :>> mass = 0.90 [kg]; :>> power = 9.38 [W]; }
        part prop        : Unit { :>> mass = 0.82 [kg]; :>> power = 0.0 [W]; }
        part unallocated : Unit { :>> mass = 1.10 [kg]; :>> power = 0.0 [W]; }

        interface imagerSupply : RegulatedSupply
            connect pcdu.rail5V to payload.supply;

        :>> dryMass = structure.mass + panels.mass + wings.mass + battery.mass
                    + pcdu.mass + obc.mass + ttc.mass + payload.mass + aocs.mass + prop.mass
                    + unallocated.mass;
        :>> propellant = 0.378 [kg];
        :>> wetMass = dryMass + propellant;
        :>> load = structure.power + panels.power + wings.power + battery.power
                 + pcdu.power + obc.power + ttc.power + payload.power + aocs.power + prop.power
                 + unallocated.power;
        :>> generation = 45.1 [W];
    }

    requirement srMass001 : LaunchMass { :>> allocation = 12.00 [kg]; }
    requirement srPwr001 : PowerRatio;
    satisfy srMass001 by eosat1;
    satisfy srPwr001 by eosat1;
}
```

*[Source: masses from subsystems/tcs.yaml network nodes (battery dry mass from its capacitance, as NUMBERS.md 1.2; propulsion unit dry mass as the brochure's 1.2 kg wet mass less the iodine, checked against the tcs.yaml capacitances); powers from sim/tools/power_budget.py, nominal_imaging profile at worst beta; generation 45.1 W and iodine 0.378 kg from O1 numbers.json and prop.yaml; allocation 12.00 kg from CDS Rev 14.1 Table 1]*

Some choices in the listing need explaining. The `unallocated` part carries the 1.10 kg by which the thermal nodes fall short of the configured 12.0 kg dry mass (extension X-01; 0.77 kg before the 0.82 kg iodine thruster replaced the 1.15 kg monopropellant module and `prop.yaml` kept the dry allocation); putting it in the model as a part with a name keeps the gap visible in every roll-up instead of hiding it in a fudge factor. The `pcdu` part, the power conditioning and distribution unit, carries zero mass and zero power: EOSAT-1's thermal model has no node for it, so its mass is somewhere inside the unallocated line, but the five-volt rail that supplies the imager has to start somewhere, and a part with a port is the only way to say where. The model thereby makes a second gap visible: a unit that exists electrically has no mass of its own in the budget. Finally, the roll-ups are written as explicit sums over named parts. The SysML v2 standard library offers aggregate functions, but an explicit sum lets a reader, and a script, check that no part has been left out.

> **Worked example 4A. Checking the EOSAT-1 SysML v2 model**
>
> *Inputs.* The listing above, read from this chapter's source file. The thermal network nodes of `subsystems/tcs.yaml` and the masses of `prop.yaml`. The power lines of `sim/tools/power_budget.py` for the nominal-imaging profile at the worst-generation beta angle, run as a separate process.
>
> *Method.* `analysis/ch04_sysml_rollup.py` extracts every `part ... : Unit` with its mass and power, checks that the `dryMass` and `load` expressions name every part exactly once, evaluates the roll-ups and the two requirement constraints, and compares each part mass with the configuration and each part power with the tool's output.
>
> *Result.* Eleven parts are parsed, and both roll-up expressions name all eleven. The dry mass is 12.00 kg, the wet mass 12.38 kg, the orbit-average load 26.49 W. SR-MASS-001 evaluates FALSE: 12.38 kg exceeds the 12.00 kg allocation by 0.38 kg. SR-PWR-001 evaluates TRUE: 45.1 W against 1.10 × 26.49 = 29.14 W, a ratio of 1.70.
>
> *Sanity checks.* Every part mass agrees with the configuration to the 0.01 kg the listing prints (largest difference 0.002 kg, the propulsion unit's 0.822 kg); the ten nodes sum to 10.90 kg and with the 1.10 kg unallocated line to the configured 12.0 kg. Every part power agrees with the tool's line to within 0.003 W, and the tool's load is 26.47 W. In the limiting case with the unallocated part removed, the dry mass would be the thermal node sum of 10.90 kg (NUMBERS.md 1.2). The ratio of 1.70 matches the tool's margin ratio.
>
> *Reading.* The model reproduces, from its own listing, the two headline facts of EOSAT-1's budgets: the power budget closes with a large margin, and the launch mass does not fit the CubeSat Design Specification's 12.00 kg. The PDR reviewer's question has a one-line answer: change the imager's mass to 1.30 kg, and the wet mass becomes 12.60 kg, a 0.60 kg excess against the same allocation, while the power constraint is unaffected.

*[Source: analysis/ch04_sysml_rollup.py, run 2026-12-01]*

Figure 4.1 draws the model's structure, its interface and its two requirement evaluations.

![Figure 4.1](figures/out/fig_d2_04_1_sysml.png)

**Figure 4.1** — The EOSAT-1 SysML v2 textual model rendered as a tree: eleven parts with mass and orbit-average power, the five-volt supply interface from the power conditioning unit to the imager, the roll-ups and the two requirement evaluations. The two outlined parts carry the model's findings: a unit with no mass node and an unallocated mass line.

*[Source: figures/scripts/fig_d2_04_1_sysml.py, which parses the listing in this chapter]*

The model is deliberately small. To make it useful through Phase C the team would add, in order: a second level of decomposition for the subsystems whose budgets are contested (the AOCS suite, the imager); mode-dependent power as attributes or as a state machine (Problem 4.1); the remaining interfaces of the N² matrix as ports and interface usages (Chapter 5); verification cases that link the requirements to the analysis scripts that check them (Chapter 13). Each addition should answer a question someone will ask at the next review.

---

## 4.3 Arcadia and Capella

### 4.3.1 Operational, system, logical and physical analysis; EPBS

Arcadia is a model-based engineering method for system, software and hardware architecture developed at Thales and published openly; Eclipse Capella is the open-source workbench that implements it [ARCADIA] [CAPELLA]. Where SysML v2 is a language that leaves the method to the user, Arcadia is a method with its own modelling concepts, organised in five perspectives that are worked through in order and linked by traceability [ARCADIA]:

- **Operational analysis** captures what the users need to accomplish, without reference to the system: operational capabilities (the ability of an organisation to provide a service that supports high-level goals), operational activities, operational entities and actors (real-world entities and the usually human, non-decomposable actors among them), the interactions between activities, operational processes and scenarios.
- **System need analysis** states what the system must do for its users: system functions, their exchanges with the actors, and functional chains that run across functions.
- **Logical architecture** describes how the system works, independently of technology: logical components, the functions allocated to them and the exchanges between them, chosen among alternatives by viewpoints.
- **Physical architecture** describes how the system will be built: behaviour components (software functions, for example) deployed on node components (hardware), making the logical architecture evolve according to implementation and technical constraints.
- **End product breakdown structure (EPBS)** identifies the configuration items that will be bought or made, which are the starting point for the product tree and the contracts.

*[Source: Voirin, Bonnet and Exertier, An Introduction to Arcadia (2015), operational, system, logical and physical analysis sections]*

The perspectives give a team a discipline that a free-form language does not: a requirement or a function must be justified by something in the perspective above it, and an architecture choice must be traceable to an operational need. The price is a fixed set of concepts that does not always fit a small spacecraft; a CubeSat team will find the operational and system perspectives the most useful, the logical one sometimes redundant, and the physical and EPBS perspectives close to the product tree it already has. Capella's current release is 7.1.0 of July 2026 [CAPELLA].

### 4.3.2 EOSAT-1 in Capella

A SpaceCDF study can be exported to a Capella project (the server's `/studies/{id}/export/capella.zip` endpoint). The exporter, `spacecdf_agents/exporters/capella/mapping.py`, builds the project with declarative modelling instructions and maps the study's content as follows: functions to the function trees of the system, logical and physical layers, with their ports as inputs and outputs; elements of the logical layer to logical components and other elements to physical components, software as behaviour components and hardware as node components; interfaces to component exchanges between component ports; exchange items to the data package; functional exchanges; function allocations to the components; requirements to a requirements module, nested by parent, with each parent stored as a folder so that the requirements viewpoint can hold the hierarchy; budgets as a property value group on each component; and provenance as a second property group so that a later import can match elements. Every element receives a stable identifier, so a re-export of the same study produces the same identifiers and can be compared with the previous one. The exporter has a matching importer.

*[Source: design/packages/spacecdf-agents/src/spacecdf_agents/exporters/capella/mapping.py (MIT), module documentation]*

Figure 4.2 shows EOSAT-1 laid out along the five perspectives. Starting from a SpaceCDF export, the team refines the model by hand in Capella; the most valuable addition is a functional chain that does not exist in the study, "deliver a scene": acquire image, store image, downlink image.

![Figure 4.2](figures/out/fig_d2_04_2_arcadia.png)

**Figure 4.2** — EOSAT-1 in the five Arcadia perspectives, from operational analysis (what the ocean scientist and the operator need to do) to the end product breakdown structure (what is bought or made). The functional chain "deliver a scene" (acquire, store, downlink) runs through the system need analysis.

*[Source: ARCADIA; figures/scripts/fig_d2_04_2_arcadia.py]*

> **Worked example 4B. The functional chain "deliver a scene"**
>
> *Inputs.* Image product size 4.0 MiB and mass memory 20 000 MB (payload.yaml); downlink rates 128 kbit/s HIGH and 16 kbit/s LOW (ttc.yaml); focal-plane readout 96 Mbit/s (payload.yaml); geometry 8192 pixels, four bands, 12 bits, 2048 lines per strip.
>
> *Method.* Model the chain as three functions linked by functional exchanges carrying the image item. Give the exchange item its size, and give each function the capacity of the component it is allocated to. Evaluate the chain's throughput and storage with `analysis/ch04_exchange_audit.py`.
>
> *Result.* The memory holds 20 000 / 4.0 = 5000 images. One image takes 262.1 s to downlink at HIGH and 2097 s (35.0 min) at LOW, so the chain closes in one pass only on the HIGH rate. The focal plane reads out at 750 times the HIGH downlink rate, so the chain is limited by the downlink and never by acquisition or storage. If the exchange item's size is computed from the focal-plane geometry instead of taken from the configuration, it is 100.7 MB, 25.2 times larger, and the chain no longer closes in one pass at any rate the transponder offers.
>
> *Sanity check.* The 262.1 s figure equals O1's number log; 5000 images equals the comment in payload.yaml, which notes that the store was deliberately left at 20 GB to make downlink the binding constraint.
>
> *Reading.* In a Capella functional chain with a sized exchange item, finding D2-DR-01 appears as a failed capacity check on the downlink function. The chain also gives the operations requirements of Chapter 2 their place in the architecture: OR-003 and the pass-planning rules act on the downlink function.

*[Source: analysis/ch04_exchange_audit.py; payload.yaml; ttc.yaml; O1 numbers.json]*

SysML v2 and Arcadia/Capella answer different needs, and a project can use both. SysML v2's textual notation fits a team that already keeps its engineering data as text under version control, makes model differences readable, and is a standard with an API; its weakness for newcomers is that it prescribes no method. Capella gives a method, a guided workbench and diagrams generated from the model; its models are stored in an XML format that is versionable but hard to read as text, and its concepts are defined by the Arcadia method, which no standards body maintains. For EOSAT-1 the textual SysML v2 model holds the budgets and requirement checks that run on every change, and the Capella model holds the operational and functional analysis that is discussed at reviews.

---

## 4.4 Exchange and the digital thread

### 4.4.1 ECSS-E-TM-10-25, ReqIF, Capella and SysML v2 exports from SpaceCDF

A digital thread is the chain of exchanges that carries engineering data from one tool to the next without retyping. Each link uses an exchange format, and each format holds some of the source's information and drops the rest. SpaceCDF, D1's concurrent-design tool, exports to four formats.

- **ECSS-E-TM-10-25A**, the ECSS technical memorandum on engineering design model data exchange for concurrent design facilities [ECSS-E-TM-10-25]. SpaceCDF writes the exchange-file layout of the open-source COMET (CDP4) server, whose public sample files it mirrors: a header, a site directory, reference data libraries with units and quantity kinds, and an engineering model with iterations holding element definitions, parameters and requirements. The exporter's own documentation notes that the annex defining the file format is restricted to ESA member states, so the layout follows the public samples by convention. The server can also push a study to a COMET instance.
- **ReqIF 1.2**, OMG's Requirements Interchange Format, a formal specification published in July 2016 for exchanging requirements between organisations that do not share a repository and between requirements tools [OMG-REQIF]. SpaceCDF's adapter writes one specification object per requirement with string attributes, a hierarchy that follows the parent links, and relations for satisfies, verifies, refines, derives and traces; it imports as well as exports.
- **Capella**, described in §4.3.2, export and import.
- **Textual SysML v2**, generated from a template: one part definition per element type, the element tree as nested parts with attributes, functions as actions, allocations, interfaces as connections, requirements as requirement definitions and usages with their text as documentation, and satisfy relationships. Export only.

*[Source: design/packages/spacecdf-agents/src/spacecdf_agents/exporters/ (ecss_10_25, reqif, capella, sysmlv2), module documentation; OMG ReqIF 1.2 specification page]*

> **Worked example 4C. What each exchange keeps**
>
> *Inputs.* The twelve fields of a D2 requirement record: identifier, text, level, parent, rationale, verification method, owner, TBD/TBC flag, TBD/TBC closure review, trace key, trace comparator, trace value. The source code of the four SpaceCDF exporters. The 47 requirements of the Chapter 2 seed set.
>
> *Method.* For each format, find in the exporter source the code that writes each field, and classify the field as carried as typed model data, carried as a string attribute, carried only as a comment, or lost. `analysis/ch04_exchange_audit.py` holds the classification and asserts, for every entry, that the code pattern it rests on is present in the source. Then write the seed set to a minimal ReqIF file using only the Python standard library, with every field as a string attribute, read it back, and count the fields whose value or type changed: once with plain string conversion, once with JSON encoding of each value.
>
> *Result.* Table 4.1, and the round trip: with plain string conversion, 127 field values in all 47 requirements come back changed in type (lists and numbers return as strings); with JSON encoding, none change.

**Table 4.1** — Carriage of the twelve requirement fields by SpaceCDF's four exports (Y typed model data, S string attribute, C comment only, – lost).

| Field | ReqIF 1.2 | Capella | SysML v2 text | ECSS-E-TM-10-25 |
|---|---|---|---|---|
| Identifier | Y | Y | Y | Y |
| Text | S | Y | Y | Y |
| Level | S | S | – | Y |
| Parent | Y | Y | C | – |
| Rationale | S | S | – | – |
| Verification method | S | – | – | – |
| Owner | S | – | – | – |
| TBD/TBC flag | S | – | – | – |
| TBD/TBC closure | S | – | – | – |
| Trace key | S | – | – | – |
| Trace comparator | S | – | – | – |
| Trace value | S | – | – | – |
| **Kept** | **12** | **5** | **2** | **3** |
| **Kept as typed data** | **2** | **3** | **2** | **3** |

*[Source: analysis/ch04_exchange_audit.py, run 2026-12-01; SpaceCDF exporter sources]*

> *Sanity check.* Each Y, S or C entry is backed by an asserted code pattern; for example the Capella level entry rests on the mapping of the requirement level to the `chapter_name` property, and the SysML v2 parent entry on the template line that writes "derived from" as a comment. The column sums are 12, 5, 2 and 3.
>
> *Reading.* Only ReqIF carries a requirement record whole, and it does so by turning almost every field into a string; SpaceCDF stores the trace value as JSON inside its string attribute for that reason, and the round trip shows why. Capella keeps the hierarchy and rationale but none of the verification or trace data. The SysML v2 export keeps the text and identity, and records the parent only as a comment that a SysML tool will not treat as a relationship; a team that wants derivation in its SysML v2 model has to add it by hand. The ECSS-E-TM-10-25 export groups requirements by level and drops the hierarchy. The practical rule for EOSAT-1 is to keep the requirement YAML as the authoritative source, export it to each tool for that tool's purpose, and never import a model back over the YAML without a field-by-field check.

Figure 4.3 summarises the exchange map.

![Figure 4.3](figures/out/fig_d2_04_3_exchange.png)

**Figure 4.3** — The exchange map around a SpaceCDF study: Capella (export and import), SysML v2 text (export), ReqIF 1.2 (export and import) and ECSS-E-TM-10-25 (export), with the number of the twelve requirement fields each keeps (worked example 4C), and the D2 requirement YAML whose traces point into the simulator configuration.

*[Source: analysis/ch04_exchange_audit.py; figures/scripts/fig_d2_04_3_exchange.py]*

### 4.4.2 From model to simulator configuration

The last link of the thread runs from the design models to the configuration the simulator, the planner and the operations team use. Two directions are possible. The configuration can be *generated* from the model, so that a change in the model reaches the simulator automatically. SpaceCDF does this for part of the configuration: its simulator exporter converts Keplerian elements into a two-line element set for `orbit.yaml` and allocates telemetry parameter identifiers (`exporters/smo/orbit_gen.py` and `param_id_allocator.py`). Or the configuration can be *traced* to the model, so that each configuration value is checked against the requirement or model value it should equal, as the Chapter 2 traces and the 4A roll-up check do.

The two directions suit different phases. Before CDR the model is authoritative: the design changes often, and generating configuration from it saves effort. After the acceptance review the as-built configuration is authoritative, because it records what was measured and loaded; the model becomes a derived view that must be updated to match, and traces confirm that it has been. The transition from one regime to the other is a configuration management event, recorded at the as-built baseline (Chapter 6). For EOSAT-1 the configuration in `sim/configs/eosat1/` is the as-built end state, and every model in this chapter is checked against it.

---

## 4.5 The CubeSat reference model and when MBSE pays for a small team

The INCOSE Space Systems Working Group has developed a CubeSat MBSE reference model, a SysML model of a generic CubeSat mission intended as a starting point that teams specialise for their own missions, with its development and distribution reported at AIAA SPACE 2016 and in later interim status papers [KASLOW-2016] [KASLOW-2017]. A reference model saves a team from setting up packages, conventions and a metamodel from nothing, which NASA-HDBK-1009A identifies as the first modelling steps. The INCOSE model is written in SysML 1.x for a commercial tool; a team using the open tools of this chapter can take its structure and conventions as guidance.

Whether modelling pays for a small team is a question of arithmetic, and the arithmetic depends on how often the baseline changes. Setting up a model costs a fixed effort; each later change costs less in the model than in the documents it replaces, because it is made once and the derived views follow. A crude break-even estimate is

$$N_{be} = \frac{E_{setup}}{e_{doc} - e_{model}}$$

where $E_{setup}$ is the effort to set up the model and $e_{doc}$ and $e_{model}$ are the efforts to propagate one change through the document set and through the model. With the illustrative values of Problem 4.6, 300 hours of set-up, 6 hours per change by documents and 2 hours by model `[ASSUMPTION]`, the break-even is 300/(6 − 2) = 75 changes.

EOSAT-1's own numbers put that figure in context. Chapter 2 measured 12 requirement change events over Phases B to D on a 47-requirement set; if each touches three artefacts (a requirement, a budget and an interface), that is 36 updates, well short of 75. Scaled to the roughly 200 requirements of a full 6U baseline at the same volatility, it becomes 51 changes and 153 updates, about twice the break-even. On the change-propagation argument alone, a model pays for a full baseline, while a teaching subset falls short of the break-even. Two other benefits sit outside the formula: the checks that run on every change (the roll-up and requirement evaluations of 4A, the consistency traces of Chapter 2), which catch errors that document review misses; and the generated views, which remove the manual RTM and budget maintenance altogether. A team that keeps its model as text, small and at review-level fidelity, keeps $E_{setup}$ low enough that the break-even arrives within Phase B.

---

## Summary

- A system model holds elements and relationships, each defined once; documents become derived views. EOSAT-1's configuration and requirement set are already models of the as-built spacecraft and the requirements; a system model adds the architecture and the expressions that compute budgets.
- NASA-HDBK-1009A adds model planning (a modelling plan as a subset of the SEMP) and model set-up (conventions, standards, package structure, metamodel) to the NASA engine, and organises the model in four pillars: requirements, behaviour, structure, parametrics.
- OMG adopted SysML v2.0, KerML 1.0 and the Systems Modeling API 1.0 in July 2025. EOSAT-1's textual model, with eleven parts, one interface, two roll-ups and two requirements, reproduces the configured dry mass of 12.00 kg and the nominal-imaging load of 26.49 W, evaluates SR-MASS-001 FALSE (12.38 kg against 12.00 kg) and SR-PWR-001 TRUE (ratio 1.70), and makes two gaps visible: the unallocated 1.10 kg and a power unit with no mass node.
- Arcadia works through operational analysis, system need analysis, logical and physical architecture and the EPBS; Capella implements it, and SpaceCDF exports to it. The functional chain "deliver a scene" closes in one pass only at the HIGH rate and exposes the image-size finding D2-DR-01.
- Of the twelve fields of a requirement record, SpaceCDF's ReqIF export keeps all twelve (two as typed data), Capella five, SysML v2 two and ECSS-E-TM-10-25 three; string typing changes 127 field values in a plain round trip and none with JSON encoding.
- MBSE pays for itself on change propagation when the number of changes exceeds set-up effort divided by the per-change saving; for EOSAT-1 that favours a model for a full baseline and a small textual model kept at review-level fidelity.

---

## Problems

**4.1** Load the EOSAT-1 listing into the SysML v2 pilot implementation's Jupyter kernel and correct any parse errors your release reports. Then extend it with power modes: give `Unit` an attribute for power in each of three modes (quiescent, nominal, nominal imaging) and write the load roll-up for each. Using O1's number log, check that your nominal-imaging total is 26.5 W.

**4.2** Write a SysML v2 requirement definition for SR-DV-001 (ΔV capability ≥ 65.76 m/s) whose subject is a propulsion part with attributes for dry mass, propellant mass and specific impulse, and whose constraint is the rocket equation. Which library function do you need for the logarithm?

**4.3** Model the EPS–payload interface with ports carrying voltage and maximum power. What current does the imager draw from the 5.0 V rail when imaging at 5.5 W, and in standby at 2.4 W? Write a constraint that the rail's maximum power is at least the imager's imaging power.

**4.4** Add an operational activity "plan imaging campaign" for the operator actor in EOSAT-1's Capella operational analysis, and trace it to at least one system function and one operations requirement of Chapter 2.

**4.5** Two models of EOSAT-1's requirements exist, one in Capella imported from SpaceCDF and one in ReqIF exported from the same study. Using Table 4.1, list the fields a reviewer can check in each, and say which model you would use for a verification status review and why.

**4.6** A team estimates that setting up a SysML v2 model costs 300 hours, that propagating a change through its document set costs 6 hours and through the model 2 hours. Compute the break-even number of changes. Compare it with the number of updates expected for a 47-requirement and a 200-requirement baseline at 25.5 % volatility over Phases B to D, if each requirement change touches three artefacts. For which of a 3U teaching mission and a 6U mission like EOSAT-1 would you recommend the model?

**4.7** Write a one-page modelling plan for a student CubeSat team, with the content NASA-HDBK-1009A lists: products supported, resources, roles, tools, conventions, accessibility and model management. State how the model is versioned and reviewed.

---

## Answers

**4.1** Open answer; the nominal-imaging total of 26.5 W is the sum of the six power lines of Table 2.2 (9.38 + 6.00 + 3.60 + 3.41 + 2.60 + 1.50 = 26.49 W), with quiescent and nominal totals of 19.8 W and 22.9 W from O1's number log.

**4.2** The constraint is `isp * g0 * ln((mDry + mProp) / mDry) >= 65.76 [m/s]`; the natural logarithm comes from the standard library's numerical functions (in the pilot implementation, the `RealFunctions` or `NumericalFunctions` packages; check your release).

**4.3** 1.10 A imaging, 0.48 A standby; constraint `rail5V.maxPower >= payload.imagingPower`.

**4.4** Open answer; a good trace links the activity to "receive commands" and "acquire image" and to OR-003 and the planner's imaging-duty rule (SR-PWR-002).

**4.5** Capella: identifier, text, level, parent, rationale. ReqIF: all twelve fields, as strings. For a verification status review use the ReqIF export, because only it carries the verification method and the TBD/TBC and trace fields; check that typed values were JSON-encoded.

**4.6** Break-even 75 changes. A 47-requirement baseline gives 12 changes and 36 updates; a 200-requirement baseline gives 51 changes and 153 updates. On change propagation the model pays for the 6U baseline; for a small 3U teaching set it pays only if the automatic checks and generated views are valued for themselves.

**4.7** Open answer.

---

## References

- [ARCADIA] Voirin, J.-L., Bonnet, S. & Exertier, D., *An Introduction to Arcadia: A Model-Based Engineering Method for System, Software and Hardware Architectural Design*, Thales/Eclipse Capella publication, 15 January 2015.
- [CAPELLA] Eclipse Foundation, *Eclipse Capella* (open-source MBSE workbench implementing Arcadia), release 7.1.0, 10 July 2026.
- [ECSS-E-TM-10-25] ECSS, *Space engineering — Engineering design model data exchange (CDF)*, ECSS-E-TM-10-25A, 20 October 2010.
- [KASLOW-2016] Kaslow, D., Ayres, B. J., Cahill, P. T., Chonoles, M. J., Hart, L., Iwata, C., Levi, A. & Yntema, R., "CubeSat Model-Based System Engineering (MBSE) Reference Model — Development and Distribution — Interim Status", AIAA SPACE 2016, AIAA 2016-5551, doi:10.2514/6.2016-5551. Author copy:.
- [KASLOW-2017] Kaslow, D., Ayres, B., Cahill, P. T., Hart, L. & Yntema, R., "Developing a CubeSat Model-Based System Engineering (MBSE) Reference Model — Interim Status #3", IEEE, 2017 (ISBN 978-1-5090-1613-6; IEEE Aerospace Conference proceedings, venue inferred from the series).
- [NASA-HDBK-1009] NASA, *NASA Systems Modeling Handbook for Systems Engineering*, NASA-HDBK-1009A, 12 March 2025.
- [OMG-REQIF] Object Management Group, *Requirements Interchange Format (ReqIF)*, Version 1.2, formal specification, July 2016.
- [OMG-SYSML2] Object Management Group, press release of 21 July 2025 announcing final adoption of the *Systems Modeling Language (SysML) version 2.0*, *Kernel Modeling Language (KerML) 1.0* and *Systems Modeling API and Services 1.0* specifications.
- [SYSML2-PILOT] Systems-Modeling, *SysML v2 Pilot Implementation* (open-source reference implementation, Jupyter kernel and Eclipse editor), release 2026-09.1, October 2026; EPL since 2026-04.
