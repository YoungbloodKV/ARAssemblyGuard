"""Reuse proven capture timing, integrity, reset and resume in a separate revision."""
import ar4_spec as spec,ar4_plan as plan,ar4_scene as scene
import complexity_runtime as core
def run(phase='proof',only=None):
    spec.configure_paths();core.reg=spec;core.plan=plan;core.scene=scene
    return core.run(phase,only)
