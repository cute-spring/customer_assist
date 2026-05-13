const API_BASE = window.location.origin;

const SAMPLE_DIALOGUE = [
  { speaker: "customer", text: "我转账转不出去" },
  { speaker: "customer", text: "提示账户存在安全风险" },
  { speaker: "customer", text: "我今天换了新手机登录" },
  { speaker: "customer", text: "能不能马上解除" },
];

const state = {
  sessionId: null,
  transcript: [],
  latestResponse: null,
  loading: false,
};

const els = {
  sessionId: document.getElementById("session-id"),
  status: document.getElementById("status-line"),
  transcript: document.getElementById("transcript-list"),
  speaker: document.getElementById("speaker"),
  text: document.getElementById("turn-text"),
  createSession: document.getElementById("create-session"),
  sendTurn: document.getElementById("send-turn"),
  loadSample: document.getElementById("load-sample"),
  stateVersion: document.getElementById("state-version"),
  primaryIntent: document.getElementById("primary-intent"),
  confidence: document.getElementById("confidence"),
  candidateIntents: document.getElementById("candidate-intents"),
  confirmedFacts: document.getElementById("confirmed-facts"),
  slots: document.getElementById("slots"),
  missingSlots: document.getElementById("missing-slots"),
  conversationSummary: document.getElementById("conversation-summary"),
  recommendedQuestions: document.getElementById("recommended-questions"),
  relatedKnowledge: document.getElementById("related-knowledge"),
  complianceNotes: document.getElementById("compliance-notes"),
  queryText: document.getElementById("query-text"),
  keywordCandidates: document.getElementById("keyword-candidates"),
  vectorCandidates: document.getElementById("vector-candidates"),
  mergedCandidates: document.getElementById("merged-candidates"),
  rerankedCandidates: document.getElementById("reranked-candidates"),
  whySelected: document.getElementById("why-selected"),
  whyNotOthers: document.getElementById("why-not-others"),
  debugMissingSlots: document.getElementById("debug-missing-slots"),
  switchReason: document.getElementById("switch-reason"),
  transcriptFlag: document.getElementById("transcript-flag"),
};

function setStatus(message) {
  els.status.textContent = message;
}

function renderList(el, items, formatter = (item) => item) {
  if (!items || items.length === 0) {
    el.innerHTML = '<li class="muted">No data yet.</li>';
    return;
  }
  el.innerHTML = items.map((item) => `<li>${formatter(item)}</li>`).join("");
}

function renderKeyValue(el, obj) {
  const entries = Object.entries(obj || {});
  if (entries.length === 0) {
    el.innerHTML = '<li class="muted">No data yet.</li>';
    return;
  }
  el.innerHTML = entries
    .map(([key, value]) => `<li><strong>${key}</strong>: <code>${JSON.stringify(value)}</code></li>`)
    .join("");
}

function renderTranscript() {
  renderList(els.transcript, state.transcript, (turn) => {
    return `<span class="speaker ${turn.speaker}">${turn.speaker}</span><span>${turn.text}</span>`;
  });
}

function renderResponse() {
  const response = state.latestResponse;
  if (!response) {
    els.stateVersion.textContent = "-";
    els.primaryIntent.textContent = "-";
    els.confidence.textContent = "-";
    els.conversationSummary.textContent = "No conversation yet.";
    renderList(els.candidateIntents, []);
    renderList(els.confirmedFacts, []);
    renderKeyValue(els.slots, {});
    renderList(els.missingSlots, []);
    renderList(els.recommendedQuestions, []);
    renderList(els.relatedKnowledge, []);
    renderList(els.complianceNotes, []);
    els.queryText.textContent = "-";
    renderList(els.keywordCandidates, []);
    renderList(els.vectorCandidates, []);
    renderList(els.mergedCandidates, []);
    renderList(els.rerankedCandidates, []);
    renderList(els.whySelected, []);
    renderList(els.whyNotOthers, []);
    renderList(els.debugMissingSlots, []);
    els.switchReason.textContent = "-";
    els.transcriptFlag.textContent = "-";
    return;
  }

  const conv = response.conversation_state;
  const assist = response.agent_assist;
  const debug = response.debug;
  const primaryIntent = conv.current_primary_intent || {};

  els.stateVersion.textContent = String(response.state_version);
  els.primaryIntent.textContent = primaryIntent.intent_id || "-";
  els.confidence.textContent = primaryIntent.confidence != null ? String(primaryIntent.confidence) : "-";
  els.conversationSummary.textContent = conv.conversation_summary || "No summary yet.";

  renderList(els.candidateIntents, conv.candidate_intents || [], (item) => {
    return `<code>${item.intent_id}</code> <span class="muted">${item.rerank_score ?? item.confidence ?? ""}</span>`;
  });
  renderList(els.confirmedFacts, conv.confirmed_facts || []);
  renderKeyValue(els.slots, conv.slots || {});
  renderList(els.missingSlots, conv.missing_slots || []);

  renderList(els.recommendedQuestions, assist.recommended_questions || []);
  renderList(els.relatedKnowledge, assist.related_knowledge_preview || [], (item) => {
    return `<strong>${item.title || item.asset_id}</strong> <span class="muted">${item.type || ""}</span>`;
  });
  renderList(els.complianceNotes, assist.compliance_notes || []);

  els.queryText.textContent = debug.query_text || "-";
  renderList(els.keywordCandidates, debug.keyword_candidates || [], (item) => {
    return `<code>${item.intent_id}</code> score=${item.keyword_score}`;
  });
  renderList(els.vectorCandidates, debug.vector_candidates || [], (item) => {
    return `<code>${item.intent_id}</code> score=${item.vector_score}`;
  });
  renderList(els.mergedCandidates, debug.merged_candidates || [], (item) => {
    return `<code>${item.intent_id}</code> recall=${item.recall_score}`;
  });
  renderList(els.rerankedCandidates, debug.reranked_candidates || [], (item) => {
    return `<code>${item.intent_id}</code> rerank=${item.rerank_score}`;
  });
  renderList(els.whySelected, (debug.explanation && debug.explanation.why_selected) || []);
  renderList(els.whyNotOthers, (debug.explanation && debug.explanation.why_not_others) || [], (item) => {
    return `<code>${item.intent_id}</code> ${item.reason}`;
  });
  renderList(els.debugMissingSlots, conv.missing_slots || []);
  els.switchReason.textContent = debug.switch_reason || "-";
  els.transcriptFlag.textContent = String(debug.full_transcript_sent_to_model);
}

async function createSession() {
  setStatus("Creating session...");
  const response = await fetch(`${API_BASE}/sessions`, { method: "POST" });
  const data = await response.json();
  state.sessionId = data.session_id;
  state.transcript = [];
  state.latestResponse = null;
  els.sessionId.textContent = data.session_id;
  renderTranscript();
  renderResponse();
  setStatus("Session ready.");
}

async function sendTurn(turn) {
  if (!state.sessionId) {
    await createSession();
  }
  const payload = turn || {
    speaker: els.speaker.value,
    text: els.text.value.trim(),
  };
  if (!payload.text) {
    setStatus("Enter a message first.");
    return;
  }

  state.loading = true;
  setStatus("Analyzing turn...");
  state.transcript.push(payload);
  renderTranscript();

  const response = await fetch(`${API_BASE}/sessions/${state.sessionId}/turns`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await response.json();
  state.latestResponse = data;
  renderResponse();
  state.loading = false;
  setStatus("Turn analyzed.");
  if (!turn) {
    els.text.value = "";
  }
}

async function loadSampleDialogue() {
  setStatus("Running sample dialogue...");
  if (!state.sessionId) {
    await createSession();
  }
  for (const turn of SAMPLE_DIALOGUE) {
    await sendTurn(turn);
    await new Promise((resolve) => window.setTimeout(resolve, 220));
  }
  setStatus("Sample dialogue finished.");
}

els.createSession.addEventListener("click", () => {
  createSession().catch((error) => setStatus(`Session error: ${error.message}`));
});

els.sendTurn.addEventListener("click", () => {
  sendTurn().catch((error) => setStatus(`Turn error: ${error.message}`));
});

els.loadSample.addEventListener("click", () => {
  loadSampleDialogue().catch((error) => setStatus(`Sample error: ${error.message}`));
});

renderTranscript();
renderResponse();
