// prediction.js - FINAL PURE JAVASCRIPT LINEAR REGRESSION (SOLVES BACKEND ERRORS)

const runForecastBtn = document.getElementById("runForecastBtn");
const predictionResultContent = document.getElementById("predictionResultContent");

let allBankData = []; 
let monthlyData = []; 

// --- PURE JS LINEAR REGRESSION CORE ---
/**
 * Calculates the slope (m) and intercept (b) for the linear regression line 
 * y = mx + b, where x is the sequence number and y is the spending amount.
 */
function calculateLinearRegression(data) {
    if (data.length < 2) {
        return { m: 0, b: data.length > 0 ? data[0].amount : 0, mse: 0 };
    }
    
    // x = sequence, y = amount
    const n = data.length;
    let sumX = 0;
    let sumY = 0;
    let sumXY = 0;
    let sumXX = 0;

    data.forEach(d => {
        const x = d.sequence;
        const y = d.amount;
        sumX += x;
        sumY += y;
        sumXY += x * y;
        sumXX += x * x;
    });

    const denominator = (n * sumXX - sumX * sumX);
    if (denominator === 0) {
         // Should not happen with diverse data, but prevents division by zero
         return { m: 0, b: sumY / n, mse: 0 }; 
    }

    // Calculate slope (m)
    const m = (n * sumXY - sumX * sumY) / denominator;
    
    // Calculate intercept (b)
    const b = (sumY - m * sumX) / n;

    // Calculate MSE for displaying loss/accuracy
    let mse = 0;
    data.forEach(d => {
        const predictedY = m * d.sequence + b;
        mse += Math.pow(predictedY - d.amount, 2);
    });
    mse /= n;

    return { m, b, mse };
}

/**
 * Predicts the spending for a given sequence number using the calculated regression line.
 */
function predictSpending(sequence, m, b) {
    // Prediction is simply y = mx + b
    const predictedAmount = m * sequence + b;
    return Math.max(0, predictedAmount); // Ensure spending is not negative
}
// --- END PURE JS CORE ---


// 1. Data Preparation and Grouping
function getMonthlySpendingData(data) {
    console.log("DEBUG: Starting getMonthlySpendingData.");
    
    const spendingMap = data.filter(d => 
        d.Category !== 'Income' && d.Category !== 'Savings' && d.Category !== 'Transfer'
    ).reduce((acc, item) => {
        const itemAmount = Number(item.Amount) || 0; 
        
        if (itemAmount > 0) {
            const key = `${item.Year}-${item.Month.toString().padStart(2, '0')}`;
            
            acc[key] = {
                amount: (acc[key] ? acc[key].amount : 0) + itemAmount,
                year: item.Year,
                month: item.Month
            };
        }
        return acc;
    }, {});

    const sortedKeys = Object.keys(spendingMap).sort();
    
    const result = sortedKeys.map((key, index) => {
        const dataPoint = spendingMap[key];
        
        return {
            sequence: index + 1, 
            month_of_year: Number(dataPoint.month) || 0, 
            year: Number(dataPoint.year) || 0, 
            amount: Number(dataPoint.amount) || 0
        };
    });
    
    const hasNaN = result.some(d => isNaN(d.amount) || isNaN(d.month_of_year) || isNaN(d.year));
    if (hasNaN) {
        console.error("CRITICAL ERROR: NaN detected in final data array. Data source is corrupted.");
        throw new Error("Invalid data structure: Non-numeric data found after cleaning.");
    }

    return result;
}

// 2. Training and Prediction Logic (Pure JS)
function runForecastPrediction() {
    try {
        console.log("DEBUG: runForecastPrediction started.");
        
        if (monthlyData.length < 2) { 
            predictionResultContent.innerHTML = '<p style="color: #d9534f;">Need at least 2 months of historical data to calculate a trend line.</p>';
            return;
        }
        
        runForecastBtn.disabled = true;
        predictionResultContent.innerHTML = '<p>Calculating Linear Regression Trend...</p>';
        
        // --- CALCULATION ---
        const lastDataPoint = monthlyData[monthlyData.length - 1];
        const lastSequence = lastDataPoint.sequence;

        // Calculate the Linear Regression parameters and MSE
        const { m, b, mse } = calculateLinearRegression(monthlyData);
        
        const finalLoss = mse.toFixed(2);
        
        // 1. Forecast Next Month (Sequence N + 1)
        const forecastedMonth = predictSpending(lastSequence + 1, m, b);
        
        // 2. Forecast Next Year (Sequence N + 12)
        const predictedMonthlySpendingInOneYear = predictSpending(lastSequence + 12, m, b);
        const forecastedYear = predictedMonthlySpendingInOneYear * 12; 

        // --- Render the results ---
        predictionResultContent.innerHTML = `
            <div style="text-align: left; padding: 10px;">
                <p style="font-size: 1.1em; margin-bottom: 5px;">Trend Calculation Complete (MSE Loss: ${finalLoss})</p>
                <hr style="border: 0; border-top: 1px solid #eee; margin: 10px 0;">
                
                <p>
                    **Forecast for Next Month:** <strong style="font-size: 1.5em; color: #5cb85c; display: block;">$${forecastedMonth.toFixed(2)}</strong>
                    <span style="font-size: 0.9em; color: #666;">(Predicted next monthly spending)</span>
                </p>
                
                <p>
                    **Forecast for Next Year Total:** <strong style="font-size: 1.5em; color: #d9534f; display: block;">$${forecastedYear.toFixed(2)}</strong>
                    <span style="font-size: 0.9em; color: #666;">(12x projected spending one year out)</span>
                </p>
            </div>
        `;

        // Update the rationale to reflect the change to pure JS
        const modelDetailsContent = document.getElementById("modelDetailsContent");
        if (modelDetailsContent) {
            modelDetailsContent.innerHTML = `
                <p>
                    This forecast uses a **Pure JavaScript Linear Regression Model**. This method calculates a best-fit straight line through your monthly spending data points.
                </p>
                <p>
                    It is the most stable method for basic trend prediction and avoids all complex asynchronous errors associated with external machine learning libraries.
                </p>
                <p>
                    **Model Structure:**
                    <ul>
                        <li>**Method:** Simple Linear Regression ($y = mx + b$).</li>
                        <li>**Input (x):** Month Sequence Number (1, 2, 3, ...).</li>
                        <li>**Output (y):** Predicted Monthly Spending.</li>
                    </ul>
                </p>
            `;
        }
        
        runForecastBtn.disabled = false;

    } catch (e) {
        console.error("FATAL ERROR during prediction:", e);
        predictionResultContent.innerHTML = `<p style="color: red;">FATAL ERROR during prediction. Error detail: ${e.message}</p>`;
        runForecastBtn.disabled = false;
    }
}


// 4. DOMContentLoaded 
document.addEventListener("DOMContentLoaded", () => {
    // NOTE: Check for TF.js removed as we are using pure JS
    
    const savedData = localStorage.getItem("bankData");
    
    if (savedData) {
        try {
            allBankData = JSON.parse(savedData).map(row => {
                const dateObj = new Date(row.Date);
                row.Year = dateObj.getFullYear();
                row.Month = dateObj.getMonth() + 1;
                
                let amountString = String(row.Amount);
                amountString = amountString.replace(/[^0-9.-]/g, ''); 
                
                row.Amount = parseFloat(amountString) || 0; 
                
                return row;
            });
            
            monthlyData = getMonthlySpendingData(allBankData);

            runForecastBtn.addEventListener("click", runForecastPrediction);
            
            if (monthlyData.length < 2) {
                predictionResultContent.innerHTML = `<p style="color: #d9534f;">Need at least 2 months of expense data for the prediction model. Currently found ${monthlyData.length} months.</p>`;
                runForecastBtn.disabled = true;
            } else {
                predictionResultContent.innerHTML = `<p>Found ${monthlyData.length} months of historical spending data. Click "Run Linear Regression Forecast" to calculate the trend.</p>`;
            }

        } catch (error) {
            console.error("Error loading or parsing data:", error);
            predictionResultContent.innerHTML = '<p style="color: #d9534f;">Error loading data. Please re-upload your statement.</p>';
            runForecastBtn.disabled = true;
        }
    } else {
        predictionResultContent.innerHTML = '<p>No bank statement uploaded. Please go to Home and upload a CSV file to enable the forecast.</p>';
        runForecastBtn.disabled = true;
    }
});