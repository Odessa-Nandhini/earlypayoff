// app.js

const API_URL = 'http://127.0.0.1:5000/predict';

// --- DUMMY DATA FOR THE GRID (SIMULATING A BACKEND API CALL) ---
const contractsData = [
    { id: 1001, name: "Alice Smith", loanType: "Mortgage", loanAmount: 250000, origRate: 4.5, marketRate: 4.1, creditScore: 780, income: 120000, dti: 0.28, state: "CA" },
    { id: 1002, name: "Bob Johnson", loanType: "Personal", loanAmount: 15000, origRate: 9.8, marketRate: 9.5, creditScore: 650, income: 55000, dti: 0.45, state: "TX" },
    { id: 1003, name: "Charlie Brown", loanType: "Auto", loanAmount: 45000, origRate: 7.1, marketRate: 6.8, creditScore: 720, income: 85000, dti: 0.35, state: "NY" },
    { id: 1004, name: "Diana Prince", loanType: "Personal", loanAmount: 5000, origRate: 12.5, marketRate: 13.0, creditScore: 590, income: 42000, dti: 0.51, state: "FL" },
    { id: 1005, name: "Eve Adams", loanType: "Auto", loanAmount: 32000, origRate: 5.2, marketRate: 5.5, creditScore: 810, income: 95000, dti: 0.15, state: "CA" },
    { id: 1006, name: "Frank White", loanType: "Mortgage", loanAmount: 180000, origRate: 5.9, marketRate: 6.2, creditScore: 690, income: 150000, dti: 0.30, state: "TX" },
    { id: 1007, name: "Grace Lee", loanType: "Personal", loanAmount: 10000, origRate: 6.5, marketRate: 4.8, creditScore: 740, income: 70000, dti: 0.22, state: "NY" },
    { id: 1008, name: "Harry Potter", loanType: "Auto", loanAmount: 50000, origRate: 6.1, marketRate: 6.5, creditScore: 630, income: 60000, dti: 0.48, state: "FL" },
    { id: 1009, name: "Ivy Green", loanType: "Mortgage", loanAmount: 80000, origRate: 7.8, marketRate: 7.0, creditScore: 790, income: 110000, dti: 0.20, state: "CA" },
    { id: 1010, name: "Jack Black", loanType: "Personal", loanAmount: 12000, origRate: 11.0, marketRate: 10.5, creditScore: 580, income: 45000, dti: 0.55, state: "TX" },
];
// ------------------------------------------------------------------

// --- VIEW MANAGEMENT ---

function showView(viewId) {
    document.querySelectorAll('.view').forEach(view => {
        view.classList.remove('active', 'fade-in');
        view.classList.add('fade-out');
    });
    const activeView = document.getElementById(viewId);
    activeView.classList.remove('fade-out');
    activeView.classList.add('active', 'fade-in');
}

function showDashboard() {
    showView('dashboard-view');
    // Clear prediction result when going back to dashboard
    document.getElementById('probability-output').textContent = '0.00%';
    document.getElementById('risk-advice').textContent = 'Select a contract and generate a prediction.';
    document.getElementById('probability-output').className = 'result-value large-text'; // Clear risk colors
    document.getElementById('current-contract-id-output').textContent = '---';
}

function showDetailView(contract) {
    showView('detail-view');

    // Populate Header
    document.getElementById('contract-id-display').textContent = contract.id;
    document.getElementById('current-contract-id-output').textContent = contract.id; // For result panel

    // Populate Form Fields
    document.getElementById('loan_amount').value = contract.loanAmount;
    document.getElementById('origination_rate').value = contract.origRate;
    document.getElementById('market_rate').value = contract.marketRate;
    document.getElementById('loan_type').value = contract.loanType;

    document.getElementById('credit_score').value = contract.creditScore;
    document.getElementById('annual_income').value = contract.income;
    document.getElementById('DTI').value = contract.dti;
    document.getElementById('state').value = contract.state;

    // Reset prediction display in detail view
    document.getElementById('probability-output').textContent = '0.00%';
    document.getElementById('risk-advice').textContent = 'Adjust details and click "Generate Prediction".';
    document.getElementById('probability-output').className = 'result-value large-text'; // Clear risk colors
}

function renderDashboard() {
    const tbody = document.getElementById('contract-grid').querySelector('tbody');
    tbody.innerHTML = ''; // Clear existing rows

    contractsData.forEach(contract => {
        const row = tbody.insertRow();
        row.insertCell().textContent = contract.id;
        row.insertCell().textContent = contract.name;
        row.insertCell().textContent = contract.loanType;
        row.insertCell().textContent = contract.marketRate + '%';
        row.insertCell().textContent = contract.creditScore;
        
        const actionCell = row.insertCell();
        const button = document.createElement('button');
        button.textContent = 'Analyze Risk';
        button.className = 'grid-action-button';
        button.onclick = () => showDetailView(contract); 
        actionCell.appendChild(button);
    });
}

// Render the dashboard when the page loads
window.onload = () => {
    renderDashboard();
    showDashboard(); // Ensure dashboard is the first view
};

// --- PREDICTION LOGIC (WITH ENHANCED VISUALS) ---

// app.js

function updateRiskDisplay(probability) {
    const outputElement = document.getElementById('probability-output');
    const adviceElement = document.getElementById('risk-advice');
    
    // Clear previous classes
    outputElement.classList.remove('risk-low', 'risk-medium', 'risk-high');
    
    let riskClass = '';
    let adviceText = '';
    let actionItem = ''; // New variable for the team message

    // --- Define Risk Tiers ---
    if (probability > 0.70) {
        riskClass = 'risk-high';
        adviceText = '🛑 HIGH RISK: Strong indication for early payoff. Immediate customer outreach recommended.';
        actionItem = '🔥 Retention offers will be provided by the **PROMetheus AI Accelerator**.'; // High Risk Action
    } else if (probability > 0.40) {
        riskClass = 'risk-medium';
        adviceText = '⚠️ MODERATE RISK: Monitor contract closely for refinance activity.';
        actionItem = 'Review contract notes and monitor market conditions.';
    } else {
        riskClass = 'risk-low';
        adviceText = '✅ LOW RISK: Contract appears stable based on current data.';
        actionItem = 'No immediate action required.';
    }
    
    // Apply styling and primary message
    outputElement.classList.add(riskClass);
    outputElement.textContent = `${(probability * 100).toFixed(2)}%`;
    
    // Update the advice text with the action item appended
    adviceElement.innerHTML = `
        <p>${adviceText}</p>
        <p class="action-message">${actionItem}</p>
    `; 
}

// Ensure you also add the small CSS snippet below to style the action message!

async function predictPayoff() {
    const currentContractId = document.getElementById('current-contract-id-output').textContent; // Get ID from output panel
    
    // Check if ID is default '---' which means no contract is selected properly
    if (currentContractId === '---') {
        alert("Please select a contract from the dashboard first.");
        return;
    }

    const button = document.getElementById('predict-button');
    button.disabled = true;
    button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Predicting...';

    const requestBody = [{
        contract_id: parseInt(currentContractId), 
        
        loan_amount: parseFloat(document.getElementById('loan_amount').value),
        origination_rate: parseFloat(document.getElementById('origination_rate').value),
        market_rate: parseFloat(document.getElementById('market_rate').value),
        loan_type: document.getElementById('loan_type').value,
        term_months: parseInt(document.getElementById('term_months').value), 

        credit_score: parseInt(document.getElementById('credit_score').value),
        annual_income: parseFloat(document.getElementById('annual_income').value),
        DTI: parseFloat(document.getElementById('DTI').value),
        state: document.getElementById('state').value,
    }];
    
    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(requestBody)
        });

        if (!response.ok) {
            throw new Error(`HTTP error! Status: ${response.status}`);
        }

        const result = await response.json();
        const probability = result.probabilities[0];
        
        updateRiskDisplay(probability);

    } catch (error) {
        console.error('Prediction failed:', error);
        document.getElementById('probability-output').textContent = 'ERROR';
        document.getElementById('risk-advice').textContent = 'Prediction failed. Check console for details.';
        document.getElementById('probability-output').classList.add('risk-high');
    } finally {
        button.disabled = false;
        button.innerHTML = '<i class="fas fa-brain"></i> Generate Prediction';
    }
}