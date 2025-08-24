// frontend/static/js/app.js

// Small helpers
const $ = (sel) => document.querySelector(sel);
const setJSON = (id, obj) => { const el = $(id); if (el) el.textContent = JSON.stringify(obj, null, 2); };

// ----------------- Resume Upload -----------------
const resumeForm = $("#resumeForm");
if (resumeForm) {
  resumeForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(resumeForm);
    const r = await fetch("/api/candidates/upload", { method: "POST", body: fd });
    const data = await r.json();
    setJSON("#resumeResult", data);
  });
}

// ----------------- Create Job -----------------
const jobForm = $("#jobForm");
if (jobForm) {
  jobForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(jobForm);
    const payload = {
      title: fd.get("title") || "",
      description: fd.get("description") || "",
    };
    const r = await fetch("/api/jobs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await r.json();
    setJSON("#jobResult", data);

    // store last job id for convenience
    if (data && data.id) {
      localStorage.setItem("lastJobId", String(data.id));
      const jobIdInput = document.querySelector("#shortlistForm input[name=jobId]");
      if (jobIdInput) jobIdInput.value = String(data.id);
    }
  });
}

// prefill job id on load
window.addEventListener("DOMContentLoaded", () => {
  const last = localStorage.getItem("lastJobId");
  const jobIdInput = document.querySelector("#shortlistForm input[name=jobId]");
  if (last && jobIdInput && !jobIdInput.value) {
    jobIdInput.value = last;
  }
});

// ----------------- Shortlist + Invite -----------------
const shortlistForm = $("#shortlistForm");
if (shortlistForm) {
  shortlistForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(shortlistForm);
    const jobId = fd.get("jobId");
    const topN = Number(fd.get("topN") || 5);

    const r = await fetch(`/api/match/${jobId}/shortlist?top_n=${topN}`);
    const data = await r.json();
    const box = $("#shortlistResult");
    if (box) box.textContent = JSON.stringify(data, null, 2);

    // render Invite Top-N button
    const inviteBtn = document.createElement("button");
    inviteBtn.className = "btn mt-3";
    inviteBtn.textContent = `Invite Top ${topN}`;
    inviteBtn.onclick = async () => {
      const payload = {
        top_n: topN,
        template: "technical",
        interview_type: "Technical Round (60 min)",
        urgency: "High Priority",
        schedule_link: "https://calendly.com/your-link" // optional
      };
      const r2 = await fetch(`/api/match/${jobId}/invite`, {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify(payload),
      });
      const inviteRes = await r2.json();
      if (box) box.textContent = JSON.stringify(inviteRes, null, 2);
    };

    // mount button under result
    const holder = document.createElement("div");
    holder.appendChild(inviteBtn);
    if (box) box.appendChild(holder);
  });
}

// ----------------- JD Generator -----------------
const jdForm = $("#jdForm");
if (jdForm) {
  jdForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(jdForm);
    const r = await fetch("/api/generate/job_description", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({
        jobTitle: fd.get("jobTitle"),
        experienceLevel: fd.get("experienceLevel"),
        yearsOfExperience: fd.get("yearsOfExperience") || "",
        department: fd.get("department") || "",
        employmentType: "Full-time",
        workLocation: fd.get("workLocation") || "",
        companySize: fd.get("companySize") || "",
        industry: fd.get("industry") || "",
        keySkills: fd.get("keySkills") || "",
        companyName: fd.get("companyName") || "[Company Name]",
        salaryRange: fd.get("salaryRange") || "Competitive",
        additionalRequirements: fd.get("additionalRequirements") || ""
      })
    });
    const data = await r.json();
    $("#jdResult").textContent = data.jobDescription || JSON.stringify(data, null, 2);
  });
}

// ----------------- Email Generator (manual) -----------------
const emailForm = $("#emailForm");
if (emailForm) {
  emailForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(emailForm);
    const r = await fetch("/api/generate/email", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({
        template: fd.get("template") || "standard",
        interviewType: fd.get("interviewType") || "Technical Round",
        urgencyLevel: fd.get("urgencyLevel") || "Normal",
        includeCalendarLink: true,
        includeInterviewPrep: true,
        requestPortfolio: false,
        selectedTimeSlot: null,
        candidateSummary: fd.get("candidateSummary") || "",
        candidateScore: Number(fd.get("candidateScore") || 8.0)
      })
    });
    const data = await r.json();
    $("#emailResult").textContent = data.email || JSON.stringify(data, null, 2);
  });
}
