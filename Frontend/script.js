async function verifyAnswer() {

    const question = document.getElementById("question").value;

    console.log("Question Sent:", question);

    const response = await fetch("/ask", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            question: question
        })
    });

    const data = await response.json();

    console.log(data);

    document.getElementById("answer").innerText = data["AI Answer"];
    document.getElementById("evidence").innerText = data["Evidence"];        // ← was "Wikipedia Evidence"
    document.getElementById("similarity").innerText = data["Similarity Score"] + " %";
    document.getElementById("status").innerText = data["Verification"];
}