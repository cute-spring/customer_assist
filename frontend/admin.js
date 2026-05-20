const API_BASE = window.location.origin;

const els = {
  status: document.getElementById("admin-status-line"),
  reviewIntentJson: document.getElementById("review-intent-json"),
  runQualityReview: document.getElementById("run-quality-review"),
  qualityReviewResult: document.getElementById("quality-review-result"),
  similarityIntentSelect: document.getElementById("similarity-intent-select"),
  runSimilarityCheck: document.getElementById("run-similarity-check"),
  similarityResult: document.getElementById("similarity-result"),
};

function setStatus(message) {
  els.status.textContent = message;
}

function setBusy(isBusy) {
  const disabled = Boolean(isBusy);
  els.runQualityReview.disabled = disabled;
  els.runSimilarityCheck.disabled = disabled;
  els.similarityIntentSelect.disabled = disabled;
}

function pretty(data) {
  return JSON.stringify(data, null, 2);
}

function seedReviewJson() {
  els.reviewIntentJson.value = pretty({
    intent_id: "draft_new_intent",
    name: "新意图草稿",
    level: 2,
    parent_intent_id: null,
    description: "客户反馈示例问题，需要新增意图处理路径。",
    positive_examples: ["示例1", "示例2", "示例3"],
    negative_examples: ["反例1", "反例2"],
    keywords: ["关键词1", "关键词2", "关键词3"],
    strong_triggers: ["触发词"],
    exclusion_keywords: ["排除词"],
    required_slots: ["channel"],
    optional_slots: ["error_message"],
    clarification_questions: [{ slot: "error_message", question: "请问系统提示了什么？" }],
    related_knowledge: [{ asset_id: "faq_xxx", title: "示例知识", type: "FAQ", priority: 1 }],
    compliance_notes: ["先核验身份后处理。"],
    risk_level: "medium",
    display_policy: {
      show_to_agent_when_confidence_above: 0.65,
      show_as_confirmed_when_confidence_above: 0.85,
    },
    status: "draft",
    priority: 100,
  });
}

async function loadIntentOptions() {
  const response = await fetch(`${API_BASE}/admin/intents`);
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }
  const data = await response.json();
  const intents = data.intents || [];
  els.similarityIntentSelect.innerHTML = intents
    .map((item) => `<option value="${item.intent_id}">${item.intent_id} (${item.status})</option>`)
    .join("");
}

async function runQualityReview() {
  let intent;
  try {
    intent = JSON.parse(els.reviewIntentJson.value || "{}");
  } catch (error) {
    throw new Error(`Invalid JSON: ${error.message}`);
  }

  const response = await fetch(`${API_BASE}/admin/review-intent`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      new_intent: intent,
      review_options: {
        compare_with_existing_intents: true,
        top_k_similar: 5,
      },
    }),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || `HTTP ${response.status}`);
  }
  els.qualityReviewResult.textContent = pretty(data);
}

async function runSimilarityCheck() {
  const intentId = els.similarityIntentSelect.value;
  if (!intentId) {
    throw new Error("Please select an intent_id.");
  }
  const response = await fetch(
    `${API_BASE}/admin/intents/${encodeURIComponent(intentId)}/similar?top_k=10`
  );
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || `HTTP ${response.status}`);
  }
  els.similarityResult.textContent = pretty(data);
}

els.runQualityReview.addEventListener("click", async () => {
  setBusy(true);
  try {
    setStatus("Running quality review...");
    await runQualityReview();
    setStatus("Quality review complete.");
  } catch (error) {
    setStatus(`Quality review error: ${error.message}`);
  } finally {
    setBusy(false);
  }
});

els.runSimilarityCheck.addEventListener("click", async () => {
  setBusy(true);
  try {
    setStatus("Running similarity check...");
    await runSimilarityCheck();
    setStatus("Similarity check complete.");
  } catch (error) {
    setStatus(`Similarity check error: ${error.message}`);
  } finally {
    setBusy(false);
  }
});

seedReviewJson();
loadIntentOptions().catch((error) => setStatus(`Load intents error: ${error.message}`));
