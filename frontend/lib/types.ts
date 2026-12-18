export type AnswerStatus =
  | "CURRENT"
  | "OUTDATED"
  | "PERIOD_SPECIFIC"
  | "CONTESTED"
  | "INSUFFICIENT"
  | "UNSUPPORTED";

export interface AskRequest {
  question: string;
  as_of?: string | null;
  top_k?: number;
  debug?: boolean;
}

export interface TemporalScope {
  kind: 'implicit_now' | 'explicit_point' | 'explicit_range';
  reference_date: string;
  start?: string | null;
  end?: string | null;
  matched_text?: string | null;
}

export interface ScoreBreakdown {
  R: number;
  T: number;
  A: number;
  E: number;
  C: number;
  S: number;
}

export interface Evidence {
  id: number;
  doc_id: string;
  chunk_id: string;
  title: string;
  issuer: string;
  source_type: string;
  authority: number;
  published_date: string;
  valid_from: string | null;
  valid_to: string | null;
  validity_state: 'valid' | 'expired' | 'future' | 'unknown';
  set_aside_reason?: 'expired' | 'future' | 'superseded' | 'overridden_by_authority' | 'overridden_by_recency' | null;
  snippet: string;
  answer_span?: string | null;
  scores: ScoreBreakdown;
}

export interface Conflict {
  chunk_a: string;
  chunk_b: string;
  sentence_a: string;
  sentence_b: string;
  contradiction_prob: number;
  resolved: boolean;
  resolution?: 'supersedes' | 'authority' | 'same_issuer_recency' | null;
  winner?: string | null;
}

export interface Claim {
  kind: 'factual' | 'meta';
  text: string;
  supported: boolean;
  entailment: number;
  evidence_id: number | null;
  citation_repaired: boolean;
}

export interface Verification {
  claims: Claim[];
  support_rate: number;
  passed: boolean;
  regenerated: boolean;
}

export interface StatusDecision {
  status: AnswerStatus;
  confidence: number;
  source: 'rules' | 'classifier' | 'hybrid';
  rule_status: AnswerStatus;
  classifier_status?: AnswerStatus | null;
  classifier_probs?: Record<string, number> | null;
  reasons: string[];
}

export interface Trace {
  timings_ms: Record<string, number>;
  candidates_first_stage: number;
  set_aside_count: number;
  llm_model: string;
}

export interface AskResponse {
  question: string;
  answer: string;
  status: AnswerStatus;
  status_decision: StatusDecision;
  temporal_scope: TemporalScope;
  evidence: Evidence[];
  set_aside: Evidence[];
  conflicts: Conflict[];
  verification: Verification | null;
  trace?: Trace | null;
}

export interface DocumentSummary {
  doc_id: string;
  title: string;
  topic: string;
  version: number | null;
  issuer: string;
  source_type: string;
  authority: number;
  published_date: string;
  valid_from: string | null;
  valid_to: string | null;
  supersedes: string | null;
  superseded_by: string | null;
}

export interface DocumentDetail extends DocumentSummary {
  content: string;
}

export interface Meta {
  version: string;
  status_mode: StatusDecision["source"];
  classifier_loaded: boolean;
  llm_provider: "ollama" | "openai_compatible" | "mock";
  llm_model: string;
  weights: Record<"alpha" | "beta" | "gamma" | "delta" | "lambda", number>;
  thresholds: Record<"TAU_REL" | "TAU_ANS" | "THETA_CONTRA" | "SIM_MIN" | "CLASSIFIER_MIN_CONFIDENCE", number>;
  models: Record<"embedding" | "reranker" | "nli" | "qa" | "classifier", string>;
}
