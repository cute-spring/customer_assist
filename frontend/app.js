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
  sampleTurnIndex: 0,
  activeSampleId: null,
  sampleDialogues: [
    {
      id: "built_in_default",
      name: "Built-in Default",
      turns: SAMPLE_DIALOGUE,
    },
  ],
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
  samplePrevTurn: document.getElementById("sample-prev-turn"),
  sampleNextTurn: document.getElementById("sample-next-turn"),
  sampleDialogueSelect: document.getElementById("sample-dialogue-select"),
  sampleName: document.getElementById("sample-name"),
  sampleJson: document.getElementById("sample-json"),
  addSample: document.getElementById("add-sample"),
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
  vectorStatus: document.getElementById("vector-status"),
  vectorError: document.getElementById("vector-error"),
  keywordCandidates: document.getElementById("keyword-candidates"),
  vectorCandidates: document.getElementById("vector-candidates"),
  mergedCandidates: document.getElementById("merged-candidates"),
  rerankStatus: document.getElementById("rerank-status"),
  rerankError: document.getElementById("rerank-error"),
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

function setUiBusy(isBusy) {
  const disabled = Boolean(isBusy);
  els.createSession.disabled = disabled;
  els.sendTurn.disabled = disabled;
  els.loadSample.disabled = disabled;
  els.samplePrevTurn.disabled = disabled;
  els.sampleNextTurn.disabled = disabled;
  els.sampleDialogueSelect.disabled = disabled;
  els.addSample.disabled = disabled;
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

function renderSampleDialogueOptions() {
  els.sampleDialogueSelect.innerHTML = state.sampleDialogues
    .map((sample, idx) => `<option value="${idx}">${sample.name}</option>`)
    .join("");
}

function validateTurns(payload) {
  if (!Array.isArray(payload) || payload.length === 0) {
    throw new Error("Sample must be a non-empty JSON array.");
  }
  for (const turn of payload) {
    if (!turn || typeof turn !== "object") {
      throw new Error("Each turn must be an object.");
    }
    if (typeof turn.speaker !== "string" || !turn.speaker.trim()) {
      throw new Error("Each turn requires a non-empty speaker string.");
    }
    if (typeof turn.text !== "string" || !turn.text.trim()) {
      throw new Error("Each turn requires a non-empty text string.");
    }
  }
  return payload;
}

async function loadSampleDialoguesFromApi() {
  const response = await fetch(`${API_BASE}/samples/dialogues`);
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }
  const data = await response.json();
  const remote = (data.samples || []).map((item) => ({
    id: item.id,
    name: `${item.name} (${item.turn_count} turns)`,
    turns: item.turns,
  }));
  state.sampleDialogues = [state.sampleDialogues[0], ...remote];
  renderSampleDialogueOptions();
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
    els.vectorStatus.textContent = "-";
    els.vectorError.textContent = "-";
    renderList(els.keywordCandidates, []);
    renderList(els.vectorCandidates, []);
    renderList(els.mergedCandidates, []);
    els.rerankStatus.textContent = "-";
    els.rerankError.textContent = "-";
    renderList(els.rerankedCandidates, []);
    renderList(els.whySelected, []);
    renderList(els.whyNotOthers, []);
    renderList(els.debugMissingSlots, []);
    els.switchReason.textContent = "-";
    els.transcriptFlag.textContent = "-";
    return;
  }

  const conv = response.conversation_state || {};
  const assist = response.agent_assist || {};
  const debug = response.debug || {};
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
  els.vectorStatus.textContent = debug.vector_status || "-";
  els.vectorError.textContent = debug.vector_error || "-";
  renderList(els.keywordCandidates, debug.keyword_candidates || [], (item) => {
    return `<code>${item.intent_id}</code> score=${item.keyword_score}`;
  });
  renderList(els.vectorCandidates, debug.vector_candidates || [], (item) => {
    return `<code>${item.intent_id}</code> score=${item.vector_score}`;
  });
  renderList(els.mergedCandidates, debug.merged_candidates || [], (item) => {
    return `<code>${item.intent_id}</code> recall=${item.recall_score}`;
  });
  els.rerankStatus.textContent = debug.rerank_status || "-";
  els.rerankError.textContent = debug.rerank_error || "-";
  renderList(els.rerankedCandidates, debug.reranked_candidates || [], (item) => {
    return `<code>${item.intent_id}</code> rerank=${item.rerank_score}`;
  });
  renderList(els.whySelected, (debug.explanation && debug.explanation.why_selected) || []);
  renderList(els.whyNotOthers, (debug.explanation && debug.explanation.why_not_others) || [], (item) => {
    return `<code>${item.intent_id}</code> ${item.reason}`;
  });
  renderList(els.debugMissingSlots, conv.missing_slots || []);
  els.switchReason.textContent = debug.switch_reason || "-";
  const transcriptFlag = debug.full_transcript_sent_to_model;
  els.transcriptFlag.textContent = transcriptFlag == null ? "-" : String(transcriptFlag);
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
  setUiBusy(true);
  try {
    setStatus("Analyzing turn...");
    state.transcript.push(payload);
    renderTranscript();

    const response = await fetch(`${API_BASE}/sessions/${state.sessionId}/turns`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || `HTTP ${response.status}`);
    }
    state.latestResponse = data;
    renderResponse();
    setStatus("Turn analyzed.");
    if (!turn) {
      els.text.value = "";
    }
  } finally {
    state.loading = false;
    setUiBusy(false);
  }
}

async function loadSampleDialogue() {
  const selected = state.sampleDialogues[Number(els.sampleDialogueSelect.value)];
  if (!selected) {
    setStatus("Please select a sample dialogue first.");
    return;
  }
  await createSession();
  state.activeSampleId = selected.id;
  state.sampleTurnIndex = 0;
  setStatus(`Sample loaded: ${selected.name}. Use Next Turn to continue.`);
}

async function playNextSampleTurn() {
  const selected = state.sampleDialogues[Number(els.sampleDialogueSelect.value)];
  if (!selected) {
    setStatus("Please select a sample dialogue first.");
    return;
  }
  if (state.activeSampleId !== selected.id || !state.sessionId) {
    await loadSampleDialogue();
  }
  if (state.sampleTurnIndex >= selected.turns.length) {
    setStatus("Sample complete. No more turns.");
    return;
  }

  const turn = selected.turns[state.sampleTurnIndex];
  await sendTurn(turn);
  state.sampleTurnIndex += 1;
  if (state.sampleTurnIndex >= selected.turns.length) {
    setStatus("Sample complete.");
    return;
  }
  setStatus(`Moved to turn ${state.sampleTurnIndex}/${selected.turns.length}.`);
}

async function playPreviousSampleTurn() {
  const selected = state.sampleDialogues[Number(els.sampleDialogueSelect.value)];
  if (!selected) {
    setStatus("Please select a sample dialogue first.");
    return;
  }
  if (state.activeSampleId !== selected.id || !state.sessionId) {
    await loadSampleDialogue();
    setStatus("At start of sample.");
    return;
  }
  if (state.sampleTurnIndex === 0) {
    setStatus("Already at the first turn.");
    return;
  }

  const targetIndex = state.sampleTurnIndex - 1;
  await createSession();
  state.activeSampleId = selected.id;
  state.sampleTurnIndex = 0;
  for (let i = 0; i < targetIndex; i += 1) {
    await sendTurn(selected.turns[i]);
    state.sampleTurnIndex += 1;
  }
  setStatus(`Moved back. Current turn ${state.sampleTurnIndex}/${selected.turns.length}.`);
}

function addSampleDialogue() {
  const name = (els.sampleName.value || "").trim();
  if (!name) {
    throw new Error("Enter a sample name.");
  }
  const raw = (els.sampleJson.value || "").trim();
  if (!raw) {
    throw new Error("Paste sample JSON first.");
  }
  const parsed = JSON.parse(raw);
  const turns = validateTurns(parsed);
  state.sampleDialogues.push({
    id: `custom_${Date.now()}`,
    name: `${name} (${turns.length} turns)`,
    turns,
  });
  renderSampleDialogueOptions();
  els.sampleDialogueSelect.value = String(state.sampleDialogues.length - 1);
  els.sampleName.value = "";
  els.sampleJson.value = "";
  setStatus("Custom sample added.");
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

els.sampleNextTurn.addEventListener("click", () => {
  playNextSampleTurn().catch((error) => setStatus(`Next turn error: ${error.message}`));
});

els.samplePrevTurn.addEventListener("click", () => {
  playPreviousSampleTurn().catch((error) => setStatus(`Previous turn error: ${error.message}`));
});

els.addSample.addEventListener("click", () => {
  try {
    addSampleDialogue();
  } catch (error) {
    setStatus(`Add sample error: ${error.message}`);
  }
});

renderTranscript();
renderResponse();
renderSampleDialogueOptions();
setUiBusy(false);
loadSampleDialoguesFromApi().catch((error) => setStatus(`Sample list error: ${error.message}`));
