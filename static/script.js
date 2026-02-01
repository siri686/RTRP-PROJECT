// Check if the user is logged in before allowing access to the main page (index.html)
if (!localStorage.getItem('loggedIn')) {
    // If the user is not logged in, redirect them to the login page
    window.location.href = 'login.html';  // Redirect to login.html
}

async function analyzeFlood() {
    const preFloodImage = document.getElementById("preFlood").files[0];
    const postFloodImage = document.getElementById("postFlood").files[0];
    const loading = document.getElementById("loading");
    const resultDiv = document.getElementById("result");

    if (!preFloodImage || !postFloodImage) {
        alert("Please upload both pre-flood and post-flood images.");
        return;
    }

    loading.style.display = "block";
    resultDiv.innerHTML = "";

    let formData = new FormData();
    formData.append("pre_flood", preFloodImage);
    formData.append("post_flood", postFloodImage);

    try {
        let response = await fetch("http://127.0.0.1:5000/analyze", {
            method: "POST",
            body: formData,
        });

        let data = await response.json();
        if (response.ok) {
            resultDiv.innerHTML = `
                <p style='color:white; font-size:18px;'>Damage Percentage: <strong>${data.damage_percentage}%</strong></p>
                <p style='color:white; font-size:18px;'>Severity Level: <strong>${data.severity}</strong></p>
                <img src="${data.processed_image_url}" alt="Processed Image" style="width:100%; max-width:600px; border-radius:10px; margin-top:10px;">
            `;
        } else {
            resultDiv.innerHTML = `
                <p style='color:red; font-size:18px;'>Error: ${data.error}</p>
            `;
        }
    } catch (error) {
        console.error("Error:", error);
        resultDiv.innerHTML = `
            <p style='color:red; font-size:18px;'>Failed to connect to the server.</p>
        `;
    } finally {
        loading.style.display = "none";
    }
}
