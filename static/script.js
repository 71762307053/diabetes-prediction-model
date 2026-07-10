document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("predictionForm");
    const resultCard = document.getElementById("resultCard");
    const submitBtn = document.getElementById("submitBtn");
    const btnText = document.getElementById("btnText");
    const btnLoader = document.getElementById("btnLoader");
    const resetBtn = document.getElementById("resetBtn");
    
    // Result elements
    const riskTitle = document.getElementById("riskTitle");
    const probabilityProgress = document.getElementById("probabilityProgress");
    const probabilityText = document.getElementById("probabilityText");
    const resultDescription = document.getElementById("resultDescription");
    const reasonsContainer = document.getElementById("reasonsContainer");
    const reasonsList = document.getElementById("reasonsList");

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        
        // UI Loading State
        btnText.classList.add("hidden");
        btnLoader.classList.remove("hidden");
        submitBtn.disabled = true;
        
        // Gather data
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());
        
        // Convert string values to floats for the backend
        for (let key in data) {
            data[key] = parseFloat(data[key]);
        }

        try {
            const response = await fetch("/predict", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(data)
            });
            
            const result = await response.json();
            
            if (response.ok) {
                showResult(result);
            } else {
                alert("Error: " + (result.detail || "Something went wrong"));
                resetBtnState();
            }
        } catch (error) {
            console.error(error);
            alert("Network error: Could not connect to the server.");
            resetBtnState();
        }
    });
    
    function showResult(result) {
        form.classList.add("hidden");
        resultCard.classList.remove("hidden");
        
        const isHighRisk = result.prediction === 1;
        
        riskTitle.textContent = result.risk_level;
        riskTitle.className = isHighRisk ? "high-risk" : "low-risk";
        
        // Parse probability (e.g., "75.50%")
        const probStr = result.probability.replace('%', '');
        const probValue = parseFloat(probStr);
        probabilityText.textContent = result.probability;
        
        // Animate circular progress dynamically
        const color = isHighRisk ? "#ef4444" : "#10b981";
        
        // Timeout to allow CSS transition to trigger
        setTimeout(() => {
            probabilityProgress.style.background = `conic-gradient(${color} ${probValue * 3.6}deg, rgba(255,255,255,0.1) 0deg)`;
        }, 100);
        
        if (isHighRisk) {
            resultDescription.textContent = "The model indicates a high likelihood of diabetes based on the provided parameters. Please consult a healthcare professional for a proper medical diagnosis.";
        } else {
            resultDescription.textContent = "The model indicates a low likelihood of diabetes. Maintaining a healthy lifestyle is always recommended.";
        }
        
        // Display SHAP reasons
        if (result.reasons && result.reasons.length > 0) {
            reasonsContainer.classList.remove("hidden");
            reasonsList.innerHTML = "";
            result.reasons.forEach(reason => {
                const li = document.createElement("li");
                li.textContent = reason;
                reasonsList.appendChild(li);
            });
        }
        
        resetBtnState();
    }
    
    function resetBtnState() {
        btnText.classList.remove("hidden");
        btnLoader.classList.add("hidden");
        submitBtn.disabled = false;
    }
    
    resetBtn.addEventListener("click", () => {
        form.reset();
        
        // Reset circular progress background
        probabilityProgress.style.background = `conic-gradient(var(--accent-primary) 0deg, rgba(255,255,255,0.1) 0deg)`;
        
        resultCard.classList.add("hidden");
        reasonsContainer.classList.add("hidden");
        form.classList.remove("hidden");
    });
});
