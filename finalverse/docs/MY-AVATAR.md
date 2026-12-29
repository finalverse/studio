# My Avatar in Studio

Use **Open Avatar Study** in the Finalverse sidebar to open a local recipe. This creates a new editable mesh in the scene. Undo removes it. The recipe has no file references, portrait, script or authority claim. It creates no in-world presence. The contact estimate is a preview. A world host must independently validate the body, current duties, contact, clearance and permission to switch. Keep the old form when a requested grip would be lost.

```json
{"schema":"finalverse.avatar/1","family":"human","seed":17,"height_cm":172,"build_pct":100,"color":"#236856","edge":"#62B6FE","greeting":"wave","gait":"calm","style":"linen","hat":"none"}
```

**Fields.** Use a seed from 0 to 4294967295, height from 135 to 210 cm, build from 70 to 140 percent and colors in hexadecimal RGB. The geometry adapter builds the selected family and its surface colors. A human can wear a cap or hood. Echo and rooted forms have no armature or walking animation. The intent fields stay in the object's `finalverse.avatar` property so an editing round trip preserves motion and style requests. Gait, greeting and detailed tailoring are handled in the performance application. A future schema needs a distinct adapter.

**Facial performance.** For a reviewed, plain Studio candidate with named facial nodes use `finalverse_creation.avatar.bake(data, head_name, frames)`. Each ordered frame supplies seconds, smile, jaw opening. The combined maximum is one. The bake checks named target coverage, creates synchronized linear weight tracks and embeds the source digest and per-node bindings. The returned report also identifies the output. Use the new tracks as the only controller. Existing animation, missing followers and unsupported bindings fail validation. Other expressions require an independently calibrated rig. Imported static head files require domain-specific size, geometry, rights and image checks beyond the preliminary `static_head` route check. Never replace the editable project with a flattened export.

This operation neither relaxes Studio's automated scene limits nor promotes visual data to physical evidence. The S2 generator's dedicated package reader requires review. Its diagnostic is distinct from admission of a bare artifact. Compatibility with earlier release clients requires retaining their original proxy. Rollback removes the optional studies from the editing scene and restores the last accepted package.

## Verification

Run `python3 -B finalverse/tests/test_avatar.py` and `blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python finalverse/tests/avatar_native.py` from the source root. Both use synthetic data. The second exercises real Studio operators via the Blender Python API.
