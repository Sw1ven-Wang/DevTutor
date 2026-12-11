# Python module layout

The contract and ORM classes retain their original wire versions, names, and database identities. The core exports remain at `careerforge.contracts` and `careerforge.models`, with implementations in each package initializer.

| Previous module | Current module |
| --- | --- |
| `careerforge.contracts_answer_completion_v166` | `careerforge.contracts.answer_completion` |
| `careerforge.contracts_assessment_v166` | `careerforge.contracts.assessment` |
| `careerforge.contracts_compat` | `careerforge.contracts.compatibility` |
| `careerforge.contracts_conversation_actions_v1` | `careerforge.contracts.conversation_actions` |
| `careerforge.contracts_conversation_actions_v2` | `careerforge.contracts.conversation_actions` |
| `careerforge.contracts_conversation_actions_v3` | `careerforge.contracts.conversation_actions` |
| `careerforge.contracts_conversation_actions_v4` | `careerforge.contracts.conversation_actions` |
| `careerforge.contracts_curation_validation` | `careerforge.contracts.curation_validation` |
| `careerforge.contracts_evolution_graph` | `careerforge.contracts.evolution_workflow` |
| `careerforge.contracts_evolution_v166` | `careerforge.contracts.evolution` |
| `careerforge.contracts_feedback_target_v1` | `careerforge.contracts.answer_feedback` |
| `careerforge.contracts_goal_amendment_v1` | `careerforge.contracts.goal_amendment` |
| `careerforge.contracts_governance` | `careerforge.contracts.governance` |
| `careerforge.contracts_jd_v166` | `careerforge.contracts.job_description` |
| `careerforge.contracts_learning_events_v166` | `careerforge.contracts.learning_events` |
| `careerforge.contracts_learning_ext` | `careerforge.contracts.learning` |
| `careerforge.contracts_learning_language` | `careerforge.contracts.learning_language` |
| `careerforge.contracts_learning_plan_v162` | `careerforge.contracts.learning_planning` |
| `careerforge.contracts_learning_scope_v166` | `careerforge.contracts.learning_scope` |
| `careerforge.contracts_linked_analysis` | `careerforge.contracts.linked_analysis` |
| `careerforge.contracts_ordinary_checker_v166` | `careerforge.contracts.ordinary_checker` |
| `careerforge.contracts_practice_dialogue_v1` | `careerforge.contracts.practice_dialogue` |
| `careerforge.contracts_privacy_ext` | `careerforge.contracts.privacy` |
| `careerforge.contracts_project_analysis_v166` | `careerforge.contracts.project_analysis` |
| `careerforge.contracts_research_v163` | `careerforge.contracts.research` |
| `careerforge.contracts_retrieval_ext` | `careerforge.contracts.retrieval` |
| `careerforge.contracts_retrieval_replay` | `careerforge.contracts.retrieval_replay` |
| `careerforge.contracts_runtime_ext` | `careerforge.contracts.workflow_runtime` |
| `careerforge.contracts_scope_binding_v166` | `careerforge.contracts.scope_binding` |
| `careerforge.contracts_scoped_review_v166` | `careerforge.contracts.scoped_review` |
| `careerforge.contracts_session_plan_v166` | `careerforge.contracts.session_planning` |
| `careerforge.contracts_session_progress_v166` | `careerforge.contracts.session_progress` |
| `careerforge.contracts_session_tutor_v166` | `careerforge.contracts.session_tutor` |
| `careerforge.contracts_streaming_ext` | `careerforge.contracts.streaming` |
| `careerforge.models_compat` | `careerforge.models.compatibility` |
| `careerforge.models_dialogue` | `careerforge.models.dialogue` |
| `careerforge.models_governance` | `careerforge.models.governance` |
| `careerforge.models_learning_ext` | `careerforge.models.learning` |
| `careerforge.models_privacy_ext` | `careerforge.models.privacy` |
| `careerforge.models_retrieval_ext` | `careerforge.models.retrieval` |
| `careerforge.models_runtime_ext` | `careerforge.models.workflow_runtime` |

The four conversation action contract families share one module. All historical versioned classes and literals remain available there.
