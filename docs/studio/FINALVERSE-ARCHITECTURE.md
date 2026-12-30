# Finalverse authoring boundaries

The native editor owns modeling, modifiers, materials, rigging, simulation, file I/O and rendering. The Apple product name and bundle identifier come from [product.json](../../finalverse/product.json). The fork preserves Blender targets and identifiers. [The startup module](../../scripts/startup/bl_ui/finalverse_studio.py) registers the workspace, sidebar, inspection, export and optional creation controls.

## Inspect, propose, approve and recover

1. Inspection assigns stable local IDs and records up to 64 scene receipts. The bounded host snapshot includes a scene ID and revision. A model can propose changes to the supported subset.
2. The [creation protocol](../../scripts/modules/finalverse_creation/protocol.py) validates closed v1 and v2 operations. The same contract covers optional local or remote providers and MCP. Plans contain data. They cannot supply Python or a publication operation.
3. [Proposal review](../../scripts/modules/finalverse_creation/review.py) verifies the stored envelope and summarizes declared references, render steps and outputs. Studio shows these before confirmation. MCP submission and status expose the summary without host approval data. References count declared IDs, not the number of resulting mesh parts. Read the full JSON to assess geometry and content.
4. Only a host approval can start a job. The host checks the scene revision and plan again, performs deterministic preflight and writes a pre-change checkpoint before applying bounded steps. Subsequent checkpoints and events allow inspection. Cancellation stops future work. To undo already applied steps, open a trusted checkpoint from the job directory, starting with checkpoint-000.blend for the original scene. Existing files on disk remain. Interrupted jobs never replay automatically.
5. The S2 loop evaluates previews and permits a bounded revision proposal. Validation and rendering run separately from model reasoning. [MCP](S1-MCP.md) requires its own SDK installation. A provider needs a configured endpoint and an available model. Offline inspection and candidate creation do not require either.

## Downstream consumers

The creation bridge offers a future integration point for Intelligence Fabric, KINETIQ or additional agents through typed proposals and read-only inspection. No new live service connection or grant is implied. S3-A proposal reports are advisory. Avatar, Character Foundry and FWD tools create studies or candidates.

An editor ID cannot establish a person's identity or a resident's authorization. Scene checks and transport hashes do not establish physical validity, asset rights or world admission. Genesis validates the candidate and enforces independent publication policy. Civilization OS operates persistent residents and worlds. Infinity displays admitted content. None of these rights can be assigned by a provider, a render or a successful export.
