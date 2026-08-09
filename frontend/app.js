const LIFF_ID = "2011023295-GBXkdlbS";

let employeeName = "";


// ------------------------------------
// Initialize LIFF
// ------------------------------------

async function main() {

    try {

        await liff.init({
            liffId: LIFF_ID
        });


        // If the employee isn't logged in,
        // send them through LINE login.

        if (!liff.isLoggedIn()) {
            liff.login();
            return;
        }


        // Get LINE profile

        const profile = await liff.getProfile();

        employeeName = profile.displayName;


        // Display employee name

        document.getElementById("employee-name")
            .textContent = employeeName;


        // Start live date/time

        updateDateTime();

        setInterval(updateDateTime, 60000);


        // Show everything tgt

        document.getElementById("clock-in-page")
            .classList.remove("hidden");


        // Clock-in button

        document.getElementById("clock-in-button")
            .addEventListener("click", clockIn);


    } catch (error) {

        console.error(error);

    }

}


// ------------------------------------
// Display current date and time
// ------------------------------------

function updateDateTime() {

    const now = new Date();


    const date = now.toLocaleDateString(
        "th-TH-u-ca-buddhist",
        {
            weekday: "long",
            day: "numeric",
            month: "long",
            year: "numeric"
        }
    );


    const time = now.toLocaleTimeString(
        "en-US",
        {
            hour: "2-digit",
            minute: "2-digit",
            hour12: false
        }
    );


    document.getElementById("date")
        .textContent = date;


    document.getElementById("time")
        .textContent = time;

}


// ------------------------------------
// Clock in
// ------------------------------------

async function clockIn() {

    const button =
        document.getElementById("clock-in-button");


    // Prevent multiple clicks

    button.disabled = true;


    try {

        // Get authenticated LINE ID token

        const idToken = liff.getIDToken();


        if (!idToken) {
            throw new Error(
                "Could not get LINE ID token."
            );
        }


        // Send token to FastAPI

        const response = await fetch(
            "/api/clock-in",
            {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    id_token: idToken
                })

            }
        );


        const data = await response.json();


        if (!response.ok) {

            throw new Error(
                data.detail || "Clock-in failed."
            );

        }


        // Hide clock-in page

        document.getElementById("clock-in-page")
            .classList.add("hidden");


        // Display success message

        document.getElementById("success-message")
            .textContent = data.message;


        document.getElementById("clock-in-success")
            .classList.remove("hidden");


    } catch (error) {

        console.error(error);

        button.disabled = false;

    }

}


main();