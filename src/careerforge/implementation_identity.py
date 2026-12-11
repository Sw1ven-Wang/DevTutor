"""Retain frozen implementation identities across the package layout migration."""

# A known refactor can carry an identity forward only when the entire live
# fingerprint matches the reviewed replacement. Any later edit uses its new
# fingerprint and remains subject to the existing replay and authority checks.
_LAYOUT_MOVE: dict[str, tuple[str, str]] = {
    "checker_evidence": (
        "a0a1ea3c6b2801e02bd21c520c2571399fea5cba6be79c3d97612fd8b64bc22b",
        "94f90288d4dff261850604e221ed754fecfc91b2fe374cdd160b4453bcb4413c",
    ),
    "evolution_graph": (
        "4379efcaa083fe746d4f03f01c3a81ceef3cd97f3341b1704095212d69bc24cb",
        "78c771103f238241f0f4a8701914e139362c5155138ad6ab679cae1d9c6b91e0",
    ),
    "feedback_target": (
        "5385a44d7b2580beaf2a3a22fa01daeb164a96f3225331fdf74177886dece8ba",
        "ddbf0aac20f4c77f175cfe972aebbd0b6f40af8abe22aa4543c4410b120d546b",
    ),
    "ordinary_checker": (
        "2d5444e86e4eb9bd81fd5ee5a7c7674f36e72db0beca3681eb5379ff030f4431",
        "40dcb232ff17b6758a57c008219655f2304f1649c105c0f0f9128f9135746a83",
    ),
    "replay.answer_completion_implementation": (
        "e76f4c857a5d5707c1721274676a26340b77f29c4de395f6d9b7a1205aa5b365",
        "9457a5a1284aab24d9c84364fbde5907e092c31da9b8cfa39bf16284edb2cc52",
    ),
    "replay.answer_continuity_implementation": (
        "3db8921176034498bb63dad093c43ec18491ea09412dc79ffbd82efee4200fcb",
        "3caa50410e23f4b944aaa67be42f45fc04b255a4665cfc34fc2820c0e42b77d7",
    ),
    "replay.answer_relevance_implementation": (
        "9578843f917aca405b16da9198ce42737914636fff1a7a63c7477be6ea8beefe",
        "3d972c7969b7bc56db1931f805285e40cdb1f1c66549f047142bb740a0166855",
    ),
    "replay.coordinator_implementation": (
        "258ab29cd53be9ca411803774cfb0fb1fc8f8d4587cf1a96264ffe36bc46544a",
        "27ed4b80cb26e2ebaff270d537ae9a05eaf5a69884b1a6137f770cc357cc29a9",
    ),
    "replay.feedback_lineage_implementation": (
        "fb19f6e29b317c64c602e4c22eef54e2711633ad75f0584a192a6216be5885bd",
        "426267ef4331295395e937834574ba83955e6d3cf606d76bcd8fa1f0680a198c",
    ),
    "replay.policy_evaluator_implementation": (
        "e5a0d31ba74db9fd69f5362aeae1ea5406711681e75bd20eab669e3dfc3f6ae4",
        "5051b6cd3b11c41fb2a04ded50fc178ac5d9df8cb87b8f3e4e0db00b70490be2",
    ),
    "replay.r3_replay_implementation": (
        "2697d6707290cf7ab8cf213e306981f8de01d6b7172479f995cb15c4003691aa",
        "d05b70189d35d58da6f102c512cf9956a2525c202c1c8170e3974186ffe3eea9",
    ),
    "replay.replay_evaluator_implementation": (
        "70dccbe1d9a8ceee2f7f51401e9b41dfda9168c5da121391d9f831d3b8e23b3a",
        "d3b16b80771c552aaeaf731acdc86ac1e205fb3d343c6bbe4a4b39406381d28f",
    ),
    "replay.retrieval_authority_implementation": (
        "04649e983afb6b31204ffc99ba6046dd04fec0d0ba24cb61d6a971dd80610ba1",
        "3f54ca26b4691c354a67a9127399bd54aabdbc4c37ce341246d8ef18f794ef02",
    ),
    "replay.retrieval_implementation": (
        "b0a29c1b6d742108ebaed83754debb5abf73bd110a9fce2476d21954ebcc137b",
        "6b16b533646b3dfd71d637183d28fa079451f2e3c0eb2a8e2b16ef057b2412b9",
    ),
    "replay.session_tutor_implementation": (
        "16742a3158d8291ed444ef5c295f2baf8c32b3c9063bef2de667d9918ace43a0",
        "a20bb3cd0b1727c943ceae00f94ba9eb96bd8fc71c446329657ecace06e68999",
    ),
    "replay.typed_contracts_implementation": (
        "b3fab5b6cde1765dd8753274584867a0601925185d0d3624987d0284288c7066",
        "ebc1920981bde2b32001be4052274c58f596834495b6cb32b4cca6258f5d2fc6",
    ),
    "replay.typed_replay_implementation": (
        "da8397cf95bbc66b2de69006e9c817c879d67163a6e773d9d4cb228e5116acae",
        "d2c6517f4f3a420e42321429540f290f7066ce51a52a26a7c50045f4a3f6fdc1",
    ),
}


def carried_digest(scope: str, live_digest: str) -> str:
    pair = _LAYOUT_MOVE.get(scope)
    return pair[1] if pair is not None and live_digest == pair[0] else live_digest
