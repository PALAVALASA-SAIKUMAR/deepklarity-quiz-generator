// frontend/app.js

const API_BASE = "http://127.0.0.1:8000/api";
let currentQuizData = []; // Store quiz data globally for scoring

// --- Tab 1: Generate Quiz ---
async function generateQuiz() {
    const urlInput = document.getElementById('urlInput').value;
    if (!urlInput.includes("wikipedia.org/wiki/")) {
        alert("Please enter a valid Wikipedia URL.");
        return;
    }

    // UI Updates
    document.getElementById('loadingIndicator').classList.remove('d-none');
    document.getElementById('quizOutput').classList.add('d-none');

    try {
        const response = await fetch(`${API_BASE}/generate-quiz`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: urlInput })
        });

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();
        // Pass false for isModal so the "Submit" button renders
        renderQuizLayout(data, document.getElementById('quizOutput'), false);
        document.getElementById('quizOutput').classList.remove('d-none');

    } catch (error) {
        alert(`Failed to generate quiz: ${error.message}`);
    } finally {
        document.getElementById('loadingIndicator').classList.add('d-none');
    }
}

// Function to render the beautiful quiz UI
function renderQuizLayout(data, container, isModal = true) {
    currentQuizData = data.quiz || [];
    
    let html = `
        <div class="card shadow-sm mb-4 animate-fade-up" style="animation-delay: 0.1s">
            <div class="card-body p-4">
                <h3 class="card-title text-primary fw-bold">${data.title}</h3>
                <p class="card-text text-secondary lh-lg">${data.summary}</p>
            </div>
        </div>
        <div class="row mb-5 animate-fade-up" style="animation-delay: 0.2s">
            <div class="col-md-6 mb-3 mb-md-0">
                <div class="card shadow-sm h-100 border-start border-4 border-primary bg-light">
                    <div class="card-body">
                        <h5 class="fw-bold text-dark mb-3">Key Entities</h5>
                        <p class="mb-1"><strong>People:</strong> <span class="text-muted">${data.key_entities?.people?.join(', ') || 'N/A'}</span></p>
                        <p class="mb-1"><strong>Orgs:</strong> <span class="text-muted">${data.key_entities?.organizations?.join(', ') || 'N/A'}</span></p>
                        <p class="mb-0"><strong>Locations:</strong> <span class="text-muted">${data.key_entities?.locations?.join(', ') || 'N/A'}</span></p>
                    </div>
                </div>
            </div>
            <div class="col-md-6">
                <div class="card shadow-sm h-100 border-start border-4 border-info bg-light">
                    <div class="card-body">
                        <h5 class="fw-bold text-dark mb-3">Related Topics</h5>
                        ${(data.related_topics || []).map(topic => `<span class="badge bg-white text-primary border border-primary me-2 mb-2 p-2">${topic}</span>`).join('')}
                    </div>
                </div>
            </div>
        </div>
        <h4 class="mb-4 fw-bold animate-fade-up" style="animation-delay: 0.3s">Quiz Questions</h4>
    `;

    // Render questions with the new interactive block layout
    const questionsHtml = currentQuizData.map((q, qIndex) => `
        <div class="card shadow-sm mb-4 quiz-card animate-fade-up" style="animation-delay: ${0.4 + (qIndex * 0.1)}s" id="qCard-${qIndex}">
            <div class="card-body p-4">
                <h5 class="fw-bold mb-4">Q${qIndex + 1}: ${q.question}</h5>
                <div class="mb-2">
                    ${q.options.map((opt, oIndex) => `
                        <label class="option-box w-100" id="box-q-${qIndex}-o-${oIndex}">
                            <input type="radio" name="q-${qIndex}" id="q-${qIndex}-o-${oIndex}" value="${opt.replace(/"/g, '&quot;')}">
                            <span>${opt}</span>
                        </label>
                    `).join('')}
                </div>
                <div id="explanation-${qIndex}" class="alert alert-info border-0 mt-3 py-3 mb-0 d-none shadow-sm rounded-3">
                    <strong class="text-info-emphasis">Explanation:</strong> <span class="text-dark">${q.explanation}</span> <br>
                    <span class="badge bg-secondary mt-2 text-uppercase">${q.difficulty}</span>
                </div>
            </div>
        </div>
    `).join('');

    let interactiveControls = '';
    if (!isModal) {
        interactiveControls = `
            <div class="text-center mt-5 mb-5 animate-fade-up" style="animation-delay: 1s">
                <button class="btn btn-primary btn-lg px-5 py-3 fw-bold shadow" id="submitQuizBtn" onclick="evaluateQuiz()">Submit Answers & See Score</button>
                <div id="quizScoreDisplay" class="d-none mt-4 p-4 rounded-4 shadow-sm bg-white"></div>
            </div>
        `;
    }

    container.innerHTML = html + questionsHtml + interactiveControls;
}

// Interactive Quiz Scoring Logic with Block Styling
function evaluateQuiz() {
    let score = 0;
    
    currentQuizData.forEach((q, index) => {
        const selectedInput = document.querySelector(`input[name="q-${index}"]:checked`);
        const explanationBox = document.getElementById(`explanation-${index}`);
        
        explanationBox.classList.remove('d-none');

        // Colorize all options based on correctness
        q.options.forEach((opt, oIndex) => {
            const inputBox = document.getElementById(`box-q-${index}-o-${oIndex}`);
            const inputRadio = document.getElementById(`q-${index}-o-${oIndex}`);
            inputRadio.disabled = true; // Disable further clicking

            if (opt === q.answer) {
                // This is the correct answer block
                inputBox.classList.add('correct-answer');
            } else if (selectedInput && selectedInput.value === opt) {
                // User selected this, but it's wrong
                inputBox.classList.add('wrong-answer');
            }
        });

        if (selectedInput && selectedInput.value === q.answer) {
            score++;
        }
    });

    // Display fancy final score
    const scoreDisplay = document.getElementById('quizScoreDisplay');
    const percentage = (score / currentQuizData.length) * 100;
    
    let feedback = '';
    let color = '';
    if (percentage === 100) { feedback = 'Perfect! Outstanding job.'; color = 'text-success'; }
    else if (percentage >= 60) { feedback = 'Great work!'; color = 'text-primary'; }
    else { feedback = 'Keep practicing!'; color = 'text-warning'; }

    scoreDisplay.innerHTML = `
        <h2 class="display-4 fw-bold ${color}">${score} / ${currentQuizData.length}</h2>
        <h4 class="text-muted mt-2">${feedback}</h4>
    `;
    scoreDisplay.classList.remove('d-none');
    document.getElementById('submitQuizBtn').classList.add('d-none');
}

// --- Tab 2: History ---
let historyData = [];

async function fetchHistory() {
    try {
        const response = await fetch(`${API_BASE}/history`);
        historyData = await response.json();
        
        const tbody = document.getElementById('historyTableBody');
        tbody.innerHTML = historyData.map((item, index) => `
            <tr>
                <td>${index + 1}</td>
                <td><strong>${item.title}</strong></td>
                <td><a href="${item.url}" target="_blank" class="text-truncate d-inline-block" style="max-width: 200px;">${item.url}</a></td>
                <td><button class="btn btn-sm btn-outline-primary" onclick="showDetails(${index})">Details</button></td>
            </tr>
        `).join('');
    } catch (error) {
        console.error("Failed to fetch history:", error);
    }
}

function showDetails(index) {
    const data = historyData[index];
    const modalBody = document.getElementById('modalBodyContent');
    
    // Pass true for isModal so it just displays the data without the interactive submit button
    renderQuizLayout(data, modalBody, true);
    
    const modal = new bootstrap.Modal(document.getElementById('detailsModal'));
    modal.show();
}