
import { useCallback, useEffect, useRef, useState } from "react";

function Workspace({ user }) {
  const documentInputRef = useRef(null);

  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [activeTab, setActiveTab] = useState("overview");
  const [showDemo, setShowDemo] = useState(false);

  // PDF upload states
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState("");
  const [uploadSuccess, setUploadSuccess] = useState(null);

  // Personal document library states
  const [documents, setDocuments] = useState([]);
  const [documentsLoading, setDocumentsLoading] = useState(true);
  const [documentsError, setDocumentsError] = useState("");

  // Fetch only the authenticated user's documents.
  const loadDocuments = useCallback(async () => {
    setDocumentsLoading(true);
    setDocumentsError("");

    try {
      const response = await fetch("http://127.0.0.1:8000/documents");
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not load documents.");
      }

      setDocuments(data.documents || []);
    } catch (err) {
      setDocumentsError(
        err.message || "Could not connect to the document library."
      );
    } finally {
      setDocumentsLoading(false);
    }
  }, []);

  // Load the personal library when the workspace opens.
  useEffect(() => {
    loadDocuments();
  }, [loadDocuments]);

  const researchPapers = documents.map((document) => document.filename);

  const pipeline = [
    "Research Planning",
    "Evidence Retrieval",
    "Report Generation",
    "Claim Verification",
  ];

  const demoVerification = {
    status: "completed",
    total_claims: 4,
    verified_claims: 2,
    results: [
      {
        claim: "RAG combines information retrieval with language generation.",
        verdict: "SUPPORTED",
        reason: "The retrieved passages describe RAG as combining external document retrieval with language generation.",
        evidence: [
          {
            filename: "Retrieval-augmented_generation_RAG_a_comprehensive.pdf",
            page: 19,
          },
        ],
      },
      {
        claim: "External document retrieval can help reduce hallucinations.",
        verdict: "SUPPORTED",
        reason: "The evidence discusses how external knowledge can help ground generated responses.",
        evidence: [
          {
            filename: "Retrieval-augmented_generation_RAG_a_comprehensive.pdf",
            page: 16,
          },
        ],
      },
      {
        claim: "Every RAG architecture completely eliminates hallucinations.",
        verdict: "UNSUPPORTED",
        reason: "The available evidence does not establish that RAG eliminates hallucinations in every situation.",
        evidence: [],
      },
      {
        claim: "All RAG implementations have identical retrieval performance.",
        verdict: "PARTIALLY_SUPPORTED",
        reason: "The retrieved passages discuss different retrieval approaches but do not establish identical performance.",
        evidence: [
          {
            filename: "researchlens_sample_paper.pdf",
            page: 3,
          },
        ],
      },
    ],
  };

  const verification = showDemo
    ? demoVerification
    : result?.verification;

  const displayedResult = showDemo ? null : result;
  const verificationResults = verification?.results || [];

  const verdictStyles = {
    SUPPORTED: "bg-emerald-500/10 text-emerald-400 border-emerald-500/20",
    PARTIALLY_SUPPORTED: "bg-amber-500/10 text-amber-400 border-amber-500/20",
    UNSUPPORTED: "bg-red-500/10 text-red-400 border-red-500/20",
    CONTRADICTED: "bg-rose-500/10 text-rose-400 border-rose-500/20",
    INSUFFICIENT_EVIDENCE: "bg-zinc-700/40 text-zinc-400 border-zinc-600",
    UNKNOWN: "bg-zinc-700/40 text-zinc-400 border-zinc-600",
  };

  async function startResearch() {
    if (!question.trim()) {
      setError("Please enter a research question.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);
    setShowDemo(false);
    setActiveTab("overview");

    try {
      const response = await fetch("http://127.0.0.1:8000/research", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Research failed.");
      }

      setResult(data);
    } catch (err) {
      setError(err.message || "Could not connect to the backend.");
    } finally {
      setLoading(false);
    }
  }

  // Handle PDF selection.
  function handleFileChange(event) {
    const file = event.target.files?.[0];

    setUploadError("");
    setUploadSuccess(null);

    if (!file) {
      setSelectedFile(null);
      return;
    }

    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setSelectedFile(null);
      setUploadError("Please select a PDF file.");
      event.target.value = "";
      return;
    }

    setSelectedFile(file);
  }

  // Upload PDF and refresh the personal library.
  async function uploadDocument() {
    if (!selectedFile) {
      setUploadError("Please select a PDF before uploading.");
      return;
    }

    setUploading(true);
    setUploadError("");
    setUploadSuccess(null);

    try {
      const formData = new FormData();
      formData.append("file", selectedFile);

      const response = await fetch("http://127.0.0.1:8000/upload", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "PDF upload failed.");
      }

      setUploadSuccess(data.document);
      setSelectedFile(null);

      if (documentInputRef.current) {
        documentInputRef.current.value = "";
      }

      // Fetch the updated library from the backend.
      await loadDocuments();

    } catch (err) {
      setUploadError(
        err.message || "Could not connect to the ResearchLens API."
      );
    } finally {
      setUploading(false);
    }
  }

  function openDemo() {
    setResult(null);
    setError("");
    setShowDemo(true);
    setActiveTab("verification");
  }

  function formatFileSize(bytes) {
    if (!bytes) return "0 KB";

    if (bytes < 1024 * 1024) {
      return `${(bytes / 1024).toFixed(1)} KB`;
    }

    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  }

  function formatUploadDate(dateString) {
    if (!dateString) return "Date unavailable";

    const date = new Date(dateString);

    if (Number.isNaN(date.getTime())) {
      return "Date unavailable";
    }

    return date.toLocaleString();
  }

  function renderVerificationPanel() {
    if (!verification) {
      return (
        <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-8 text-center">
          <div className="text-4xl mb-4">◈</div>
          <h3 className="text-lg font-semibold">
            Verification not available
          </h3>
          <p className="text-sm text-zinc-500 mt-2 max-w-lg mx-auto">
            Run a research query to generate and verify factual claims
            against your retrieved research evidence.
          </p>
        </div>
      );
    }

    const counts = {
      SUPPORTED: 0,
      PARTIALLY_SUPPORTED: 0,
      UNSUPPORTED: 0,
      CONTRADICTED: 0,
      INSUFFICIENT_EVIDENCE: 0,
      UNKNOWN: 0,
    };

    verificationResults.forEach((item) => {
      const verdict = item.verdict || "UNKNOWN";
      counts[verdict] = (counts[verdict] || 0) + 1;
    });

    return (
      <div className="space-y-6">
        <div className="flex flex-col md:flex-row md:justify-between md:items-center gap-3">
          <div>
            <h3 className="text-xl font-semibold">Claim Verification</h3>
            <p className="text-sm text-zinc-500 mt-1">
              Independent evidence assessment of generated research claims.
            </p>
          </div>

          <span className="text-xs px-3 py-2 rounded-full border border-emerald-500/20 bg-emerald-500/10 text-emerald-400">
            ● Verification results available
          </span>
        </div>

        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-5">
            <p className="text-xs text-zinc-500">Total Claims</p>
            <p className="text-3xl font-semibold mt-2">
              {verification.total_claims}
            </p>
          </div>

          <div className="bg-zinc-900 border border-emerald-500/20 rounded-xl p-5">
            <p className="text-xs text-emerald-400">Supported</p>
            <p className="text-3xl font-semibold text-emerald-400 mt-2">
              {counts.SUPPORTED}
            </p>
          </div>

          <div className="bg-zinc-900 border border-amber-500/20 rounded-xl p-5">
            <p className="text-xs text-amber-400">Partially Supported</p>
            <p className="text-3xl font-semibold text-amber-400 mt-2">
              {counts.PARTIALLY_SUPPORTED}
            </p>
          </div>

          <div className="bg-zinc-900 border border-red-500/20 rounded-xl p-5">
            <p className="text-xs text-red-400">
              Unsupported / Contradicted
            </p>
            <p className="text-3xl font-semibold text-red-400 mt-2">
              {counts.UNSUPPORTED + counts.CONTRADICTED}
            </p>
          </div>
        </div>

        <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-6">
          <div className="flex justify-between items-center mb-4">
            <h4 className="font-semibold">Verification Overview</h4>
            <span className="text-xs text-zinc-500">
              {verification.verified_claims} fully supported
            </span>
          </div>

          <div className="flex h-3 rounded-full overflow-hidden bg-zinc-800">
            {verification.total_claims > 0 && (
              <>
                <div
                  className="bg-emerald-500"
                  style={{
                    width: `${(counts.SUPPORTED / verification.total_claims) * 100}%`,
                  }}
                />
                <div
                  className="bg-amber-400"
                  style={{
                    width: `${(counts.PARTIALLY_SUPPORTED / verification.total_claims) * 100}%`,
                  }}
                />
                <div
                  className="bg-red-500"
                  style={{
                    width: `${(counts.UNSUPPORTED / verification.total_claims) * 100}%`,
                  }}
                />
                <div
                  className="bg-rose-500"
                  style={{
                    width: `${(counts.CONTRADICTED / verification.total_claims) * 100}%`,
                  }}
                />
              </>
            )}
          </div>

          <div className="flex flex-wrap gap-5 mt-4 text-xs text-zinc-400">
            <span>● Supported</span>
            <span>● Partially supported</span>
            <span>● Unsupported</span>
            <span>● Contradicted</span>
          </div>
        </div>

        <div>
          <h4 className="text-lg font-semibold mb-4">
            Individual Claim Analysis
          </h4>

          {verificationResults.length === 0 && (
            <p className="text-sm text-zinc-500 bg-zinc-900 p-5 rounded-xl">
              No factual claims were extracted for verification.
            </p>
          )}

          <div className="space-y-4">
            {verificationResults.map((item, index) => (
              <div
                key={index}
                className="bg-zinc-900 border border-zinc-800 rounded-xl p-5"
              >
                <div className="flex flex-col md:flex-row md:justify-between gap-3">
                  <div className="flex gap-3">
                    <span className="text-zinc-500 text-sm">
                      #{index + 1}
                    </span>
                    <p className="text-sm font-medium leading-6">
                      {item.claim}
                    </p>
                  </div>

                  <span
                    className={`self-start text-xs px-3 py-1.5 rounded-full border whitespace-nowrap ${verdictStyles[item.verdict] || verdictStyles.UNKNOWN
                      }`}
                  >
                    {item.verdict?.replaceAll("_", " ") || "UNKNOWN"}
                  </span>
                </div>

                <div className="mt-4 bg-zinc-950 rounded-lg p-4">
                  <p className="text-xs text-zinc-500 mb-2">
                    VERIFICATION REASON
                  </p>
                  <p className="text-sm text-zinc-300 leading-6">
                    {item.reason || "No explanation provided."}
                  </p>
                </div>

                <div className="mt-4">
                  <p className="text-xs text-zinc-500 mb-3">
                    SUPPORTING EVIDENCE
                  </p>

                  {item.evidence?.length > 0 ? (
                    <div className="space-y-2">
                      {item.evidence.map((source, sourceIndex) => (
                        <div
                          key={sourceIndex}
                          className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 bg-zinc-950 border border-zinc-800 rounded-lg p-3"
                        >
                          <p className="text-xs text-blue-400 break-all">
                            📄 {source.filename}
                          </p>
                          <span className="text-xs text-zinc-400 whitespace-nowrap">
                            Page {source.page}
                          </span>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs text-zinc-500">
                      No supporting evidence was assigned to this claim.
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>

        <p className="text-xs text-zinc-600 leading-5">
          Verification is an AI-assisted assessment against retrieved
          passages. A supported verdict does not independently establish
          that a research claim is universally true.
        </p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#09090b] text-zinc-100 flex">
      {/* Sidebar */}
      <aside className="w-72 min-h-screen border-r border-zinc-800 p-6 hidden md:block shrink-0">
        <h1 className="text-2xl font-bold text-blue-400">
          ResearchLens
        </h1>

        <p className="text-xs text-zinc-500 mt-2">
          AI Research Workspace
        </p>

        <div className="mt-10 space-y-2">
          {[
            ["overview", "⌂", "Overview"],
            ["papers", "◈", "Research Papers"],
            ["evidence", "⌕", "Evidence Explorer"],
            ["verification", "✓", "Claim Verification"],
            ["reports", "▤", "Research Reports"],
          ].map(([id, icon, label]) => (
            <button
              key={id}
              onClick={() => setActiveTab(id)}
              className={`w-full flex items-center gap-3 text-left text-sm px-3 py-3 rounded-lg transition ${activeTab === id
                  ? "bg-blue-500/10 text-blue-400"
                  : "text-zinc-400 hover:bg-zinc-800 hover:text-white"
                }`}
            >
              <span>{icon}</span>
              {label}
            </button>
          ))}
        </div>

        <div className="mt-12 border-t border-zinc-800 pt-6">
          <p className="text-xs text-zinc-500 font-semibold mb-5">
            RESEARCH LIBRARY
          </p>

          {documentsLoading ? (
            <p className="text-xs text-zinc-500">
              Loading documents...
            </p>
          ) : documentsError ? (
            <p className="text-xs text-red-400">
              Could not load library.
            </p>
          ) : researchPapers.length === 0 ? (
            <p className="text-xs text-zinc-500">
              No papers uploaded yet.
            </p>
          ) : (
            <div className="space-y-5">
              {researchPapers.map((paper, index) => (
                <div key={`${paper}-${index}`} className="flex items-start gap-3">
                  <span className="text-blue-400">📄</span>
                  <p className="text-xs text-zinc-300 break-words">
                    {paper}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="mt-10 border-t border-zinc-800 pt-5">
          <p className="text-xs text-zinc-500">RESEARCHLENS</p>
          <p className="text-xs text-zinc-600 mt-2">
            Evidence-driven research intelligence
          </p>
        </div>
      </aside>

      {/* Main Workspace */}
      <main className="flex-1 min-w-0 p-5 md:p-10">
        <div className="flex flex-col sm:flex-row sm:justify-between sm:items-center gap-4">
          <div>
            <h2 className="text-2xl font-semibold">
              {activeTab === "overview" && "Research Workspace"}
              {activeTab === "papers" && "Research Papers"}
              {activeTab === "evidence" && "Evidence Explorer"}
              {activeTab === "verification" && "Claim Verification"}
              {activeTab === "reports" && "Research Reports"}
            </h2>
            <p className="text-sm text-zinc-500 mt-2">
              Explore, analyse and verify research evidence.
            </p>
            {user?.email && (
              <p className="text-xs text-zinc-600 mt-1">
                Personal workspace · {user.email}
              </p>
            )}
          </div>

          <span className="text-xs bg-emerald-500/10 text-emerald-400 px-3 py-2 rounded-full self-start">
            ● System Ready
          </span>
        </div>

        {/* Mobile Navigation */}
        <div className="flex md:hidden gap-2 overflow-x-auto mt-6 pb-2">
          {[
            ["overview", "Overview"],
            ["papers", "Papers"],
            ["evidence", "Evidence"],
            ["verification", "Verify"],
            ["reports", "Reports"],
          ].map(([id, label]) => (
            <button
              key={id}
              onClick={() => setActiveTab(id)}
              className={`text-xs px-3 py-2 rounded-lg whitespace-nowrap ${activeTab === id
                  ? "bg-blue-600 text-white"
                  : "bg-zinc-900 text-zinc-400"
                }`}
            >
              {label}
            </button>
          ))}
        </div>

        {/* Overview */}
        {activeTab === "overview" && (
          <>
            <section className="mt-10 bg-zinc-900 border border-zinc-800 rounded-xl p-6">
              <h3 className="text-lg font-medium">
                What would you like to research?
              </h3>

              <textarea
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="Ask a complex research question..."
                className="w-full mt-5 h-32 bg-zinc-950 border border-zinc-800 rounded-lg p-4 outline-none focus:border-blue-500 resize-none text-sm"
              />

              <div className="flex flex-wrap justify-between items-center gap-3 mt-4">
                <button
                  onClick={openDemo}
                  className="text-xs text-zinc-400 hover:text-blue-400"
                >
                  Preview Verification Panel →
                </button>

                <button
                  onClick={startResearch}
                  disabled={loading}
                  className="bg-blue-600 hover:bg-blue-500 disabled:bg-zinc-700 px-6 py-2.5 rounded-lg text-sm font-medium"
                >
                  {loading ? "Researching..." : "Start Research →"}
                </button>
              </div>

              {error && (
                <p className="text-red-400 text-sm mt-4 break-words">
                  {error}
                </p>
              )}
            </section>

            <section className="mt-10">
              <h3 className="text-lg font-medium mb-5">
                Research Pipeline
              </h3>

              <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
                {pipeline.map((item, index) => (
                  <div
                    key={index}
                    className="bg-zinc-900 border border-zinc-800 p-5 rounded-xl"
                  >
                    <p className="text-xs text-blue-400">
                      STEP 0{index + 1}
                    </p>
                    <p className="text-sm mt-3">{item}</p>
                    <p className="text-xs text-zinc-500 mt-2">
                      {result
                        ? index === 3 && !result.verification
                          ? "Not available"
                          : "Completed"
                        : loading
                          ? "Processing..."
                          : "Waiting"}
                    </p>
                  </div>
                ))}
              </div>
            </section>

            {displayedResult && (
              <section className="mt-10 space-y-8">
                <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-6">
                  <h3 className="text-lg font-semibold mb-4">
                    Research Plan
                  </h3>

                  {displayedResult.research_plan?.sub_questions?.map((item) => (
                    <div
                      key={item.id}
                      className="border-b border-zinc-800 py-4 last:border-0"
                    >
                      <p className="text-sm text-blue-400">
                        {item.id}. {item.question}
                      </p>
                      <p className="text-xs text-zinc-500 mt-2">
                        {item.purpose}
                      </p>
                    </div>
                  ))}
                </div>

                <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-6">
                  <h3 className="text-lg font-semibold mb-5">
                    Evidence Explorer
                  </h3>

                  {Object.entries(displayedResult.evidence || {}).map(
                    ([area, items]) => (
                      <div key={area} className="mb-6">
                        <h4 className="text-sm text-blue-400 mb-3">
                          {area}
                        </h4>

                        {items.map((item, index) => (
                          <div
                            key={index}
                            className="bg-zinc-950 border border-zinc-800 rounded-lg p-4 mb-3"
                          >
                            <p className="text-xs text-emerald-400 mb-2">
                              {item.filename} · Page {item.page}
                            </p>
                            <p className="text-sm text-zinc-300 leading-6">
                              {item.text}
                            </p>
                            <p className="text-xs text-zinc-600 mt-3">
                              Similarity score: {item.score?.toFixed(3)}
                            </p>
                          </div>
                        ))}
                      </div>
                    )
                  )}
                </div>

                <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-6">
                  <h3 className="text-lg font-semibold mb-5">
                    Generated Research Report
                  </h3>

                  <pre className="whitespace-pre-wrap text-sm text-zinc-300 leading-7 font-sans">
                    {displayedResult.report}
                  </pre>
                </div>
              </section>
            )}
          </>
        )}

        {/* Verification Page */}
        {activeTab === "verification" && (
          <section className="mt-10">
            {renderVerificationPanel()}
          </section>
        )}

        {/* Evidence Page */}
        {activeTab === "evidence" && (
          <section className="mt-10 bg-zinc-900 border border-zinc-800 rounded-xl p-6">
            <h3 className="text-lg font-semibold mb-4">
              Retrieved Research Evidence
            </h3>

            {displayedResult?.evidence ? (
              Object.entries(displayedResult.evidence).map(
                ([area, items]) => (
                  <div key={area} className="mb-8">
                    <h4 className="text-sm text-blue-400 mb-3">
                      {area}
                    </h4>
                    {items.map((item, index) => (
                      <div
                        key={index}
                        className="bg-zinc-950 border border-zinc-800 rounded-lg p-4 mb-3"
                      >
                        <p className="text-xs text-emerald-400 mb-2">
                          {item.filename} · Page {item.page}
                        </p>
                        <p className="text-sm text-zinc-300 leading-6">
                          {item.text}
                        </p>
                        <p className="text-xs text-zinc-600 mt-3">
                          Similarity score: {item.score?.toFixed(3)}
                        </p>
                      </div>
                    ))}
                  </div>
                )
              )
            ) : (
              <p className="text-sm text-zinc-500">
                Run a research query to explore retrieved evidence.
              </p>
            )}
          </section>
        )}

        {/* Research Papers Page */}
        {activeTab === "papers" && (
          <section className="mt-10 space-y-6">
            {/* Upload Area */}
            <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-6">
              <h3 className="text-lg font-semibold">
                Upload Research Paper
              </h3>
              <p className="text-sm text-zinc-500 mt-2">
                Add a PDF to your research knowledge base. ResearchLens
                will extract its text, generate embeddings and index it
                for semantic retrieval.
              </p>

              <div className="mt-6 border border-dashed border-zinc-700 rounded-xl p-6 md:p-8">
                <div className="text-center">
                  <div className="text-4xl mb-3">📄</div>
                  <p className="text-sm font-medium">
                    Select a research PDF
                  </p>
                  <p className="text-xs text-zinc-500 mt-2">
                    PDF files only
                  </p>

                  <input
                    ref={documentInputRef}
                    type="file"
                    accept=".pdf,application/pdf"
                    onChange={handleFileChange}
                    className="block w-full max-w-sm mx-auto mt-5 text-xs text-zinc-400 file:mr-4 file:rounded-lg file:border-0 file:bg-blue-600 file:px-4 file:py-2 file:text-white hover:file:bg-blue-500 file:cursor-pointer"
                  />
                </div>

                {selectedFile && (
                  <div className="mt-5 bg-zinc-950 border border-zinc-800 rounded-lg p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
                    <div className="min-w-0">
                      <p className="text-sm text-zinc-200 break-all">
                        📄 {selectedFile.name}
                      </p>
                      <p className="text-xs text-zinc-500 mt-1">
                        {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB
                      </p>
                    </div>

                    <button
                      onClick={uploadDocument}
                      disabled={uploading}
                      className="bg-blue-600 hover:bg-blue-500 disabled:bg-zinc-700 px-5 py-2.5 rounded-lg text-sm font-medium whitespace-nowrap"
                    >
                      {uploading ? "Processing PDF..." : "Upload & Index →"}
                    </button>
                  </div>
                )}

                {uploading && (
                  <div className="mt-5">
                    <div className="h-1.5 rounded-full bg-zinc-800 overflow-hidden">
                      <div className="h-full w-1/2 bg-blue-500 rounded-full animate-pulse" />
                    </div>
                    <p className="text-xs text-blue-400 mt-3 text-center">
                      Extracting text, generating embeddings and indexing...
                    </p>
                  </div>
                )}

                {uploadError && (
                  <div className="mt-5 bg-red-500/10 border border-red-500/20 rounded-lg p-4">
                    <p className="text-sm text-red-400">
                      {uploadError}
                    </p>
                  </div>
                )}

                {uploadSuccess && (
                  <div className="mt-5 bg-emerald-500/10 border border-emerald-500/20 rounded-lg p-4">
                    <p className="text-sm text-emerald-400 font-medium">
                      ✓ PDF indexed successfully!
                    </p>
                    <p className="text-xs text-zinc-300 mt-2 break-all">
                      {uploadSuccess.filename}
                    </p>
                    <div className="grid grid-cols-3 gap-3 mt-4">
                      <div>
                        <p className="text-xl font-semibold text-white">
                          {uploadSuccess.total_pages}
                        </p>
                        <p className="text-xs text-zinc-500">Pages</p>
                      </div>
                      <div>
                        <p className="text-xl font-semibold text-white">
                          {uploadSuccess.total_chunks}
                        </p>
                        <p className="text-xs text-zinc-500">Chunks</p>
                      </div>
                      <div>
                        <p className="text-xl font-semibold text-white">
                          {uploadSuccess.total_embeddings}
                        </p>
                        <p className="text-xs text-zinc-500">Embeddings</p>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Personal Research Library */}
            <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-6">
              <div className="flex flex-col sm:flex-row sm:justify-between sm:items-center gap-2">
                <div>
                  <h3 className="text-lg font-semibold">
                    My Research Library
                  </h3>
                  <p className="text-sm text-zinc-500 mt-2">
                    Your personal indexed research documents.
                  </p>
                </div>

                <div className="flex items-center gap-3">
                  <span className="text-xs text-blue-400 bg-blue-500/10 px-3 py-2 rounded-full">
                    {documents.length} documents
                  </span>

                  <button
                    onClick={loadDocuments}
                    disabled={documentsLoading}
                    className="text-xs border border-zinc-700 hover:border-blue-500 text-zinc-300 px-3 py-2 rounded-lg disabled:opacity-50"
                  >
                    {documentsLoading ? "Loading..." : "↻ Refresh"}
                  </button>
                </div>
              </div>

              {documentsLoading ? (
                <p className="text-sm text-zinc-500 mt-6">
                  Loading your research library...
                </p>
              ) : documentsError ? (
                <div className="mt-6 bg-red-500/10 border border-red-500/20 rounded-lg p-4">
                  <p className="text-sm text-red-400">
                    {documentsError}
                  </p>
                  <button
                    onClick={loadDocuments}
                    className="text-xs text-blue-400 mt-3 hover:text-blue-300"
                  >
                    Try again →
                  </button>
                </div>
              ) : documents.length === 0 ? (
                <div className="mt-6 border border-dashed border-zinc-700 rounded-xl p-8 text-center">
                  <div className="text-3xl mb-3">📚</div>
                  <p className="text-sm text-zinc-300">
                    Your research library is empty.
                  </p>
                  <p className="text-xs text-zinc-500 mt-2">
                    Upload your first research paper to get started.
                  </p>
                </div>
              ) : (
                <div className="mt-6 space-y-3">
                  {documents.map((document) => (
                    <div
                      key={document.filename}
                      className="flex flex-col sm:flex-row sm:items-center gap-4 bg-zinc-950 border border-zinc-800 p-4 rounded-lg"
                    >
                      <span className="text-2xl">📄</span>

                      <div className="min-w-0 flex-1">
                        <p className="text-sm break-all text-zinc-200">
                          {document.filename}
                        </p>

                        <div className="flex flex-wrap gap-x-4 gap-y-1 mt-2">
                          <p className="text-xs text-zinc-500">
                            {formatFileSize(document.size_bytes)}
                          </p>
                          <p className="text-xs text-zinc-500">
                            Uploaded: {formatUploadDate(document.uploaded_at)}
                          </p>
                        </div>
                      </div>

                      <span className="text-xs text-emerald-400 self-start sm:self-center">
                        ● Indexed
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </section>
        )}

        {/* Reports Page */}
        {activeTab === "reports" && (
          <section className="mt-10 bg-zinc-900 border border-zinc-800 rounded-xl p-6">
            <h3 className="text-lg font-semibold">
              Research Reports
            </h3>

            {displayedResult?.report ? (
              <>
                <p className="text-xs text-zinc-500 mt-2">
                  Latest research report
                </p>
                <pre className="mt-6 whitespace-pre-wrap text-sm text-zinc-300 leading-7 font-sans">
                  {displayedResult.report}
                </pre>
              </>
            ) : (
              <p className="text-sm text-zinc-500 mt-4">
                Your generated reports will appear here after completing research.
              </p>
            )}
          </section>
        )}
      </main>
    </div>
  );
}

export default Workspace;
