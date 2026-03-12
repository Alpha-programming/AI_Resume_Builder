console.log("Custom JS Loaded");

document.addEventListener("DOMContentLoaded", function(){

function updatePreview(){

    const first = document.querySelector('[name="first_name"]');
    const last = document.querySelector('[name="last_name"]');
    const email = document.querySelector('[name="email"]');
    const summary = document.querySelector('[name="summary_raw"]');
    const exp = document.querySelector('[name="experience_raw"]');

    const namePreview = document.getElementById("preview-name");
    const emailPreview = document.getElementById("preview-email");
    const summaryPreview = document.getElementById("preview-summary");
    const expPreview = document.getElementById("preview-experience");

    if(first && last && namePreview){
        namePreview.innerText = first.value + " " + last.value;
    }

    if(email && emailPreview){
        emailPreview.innerText = email.value;
    }

    if(summary && summaryPreview){
        summaryPreview.innerText = summary.value;
    }

    if(exp && expPreview){
        expPreview.innerText = exp.value;
    }
}

/* Attach event only to resume form */

const form = document.getElementById("resume-form");

if(form){
    form.addEventListener("input", updatePreview);
}

/* Update preview on page load */

updatePreview();

});