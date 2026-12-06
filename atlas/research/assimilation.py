"""Research handoff to the existing ASAS coordinator, not a new scheduler."""
from atlas.asas import ASASCoordinator
from atlas.executive.models import Mission, MissionRoute


def research_capsule(batch_id: str, refs: list[str], ministries: list[str]) -> dict:
    mission = Mission(mission_id=batch_id, objective="Review research and validate candidate capabilities",
                      required_skills=("scientific_validation",), external_action=False)
    route = MissionRoute(mission_id=batch_id,
                         primary_ministries=tuple(sorted(set(ministries or ["research_evolution"]))),
                         transversal_bodies=(), missing_skills=(), human_approval_required=True,
                         rationale=("No automatic promotion of evidence or deployment",))
    coordinator = ASASCoordinator()
    capsule = coordinator.build_capsule(mission, identity_kernel={"scope": "research"},
        invariants=("no_automatic_promotion", "preserve_source_provenance"),
        evidence_refs=refs, uncertainties=("source identity does not imply independence",),
        open_tasks=("review evidence", "validate capability against baseline"))
    plan = coordinator.coordinate(route, capsule)
    return {"capsule_id": capsule.capsule_id, "integrity_hash": capsule.integrity_hash(),
            "synthesis_owner": plan.synthesis_owner, "ministries": list(plan.primary_ministries),
            "dependency_edges": [list(edge) for edge in plan.dependency_edges],
            "approval_required": plan.approval_required, "stage": "review_required"}
