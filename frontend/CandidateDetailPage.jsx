import { useLocation, useNavigate } from "react-router-dom";
import { useState } from "react";
export default function CandidateDetailPage() {

  const location = useLocation();
  const navigate = useNavigate();
  const [overrideRecommendation, setOverrideRecommendation] = useState("");
  const [overrideReason, setOverrideReason] = useState("");

  const candidate = location.state?.candidate;

  const submitOverride = async () => {
    console.log("FULL CANDIDATE:", candidate)
    console.log(candidate)
    

  try {

    const response = await fetch(
      "http://127.0.0.1:8000/api/overrides",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
            candidate_id: candidate.id,
            dimension: "total",
            new_score:
            overrideRecommendation === "HIRE"
                ? 9
                : overrideRecommendation === "REVIEW"
                ? 6
                : 3,
            reason: overrideReason,
            override_by: "HR"
        })
      }
    );

    if (response.ok) {
      alert("Override submitted successfully");
    } else {
      const text = await response.text();
      console.log(text);
      alert(text);
    }

  } catch (error) {
    console.error(error);
    alert("Error submitting override");
  }
};

  if (!candidate) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="bg-white p-8 rounded-2xl shadow-lg text-center">
          <h1 className="text-3xl font-bold text-red-500 mb-4">
            No Candidate Data Found
          </h1>

          <button
            onClick={() => navigate(-1)}
            className="bg-blue-600 text-white px-6 py-3 rounded-xl"
          >
            Go Back
          </button>
        </div>
      </div>
    );
  }

  const scores = candidate.scores || {};

  return (
    <div className="p-8">

      <h1 className="text-4xl font-bold mb-2">
        {candidate.name}
      </h1>

      <p className="text-gray-500 mb-8">
        {candidate.email}
      </p>

      <div className="grid grid-cols-2 gap-6">

        <div className="bg-white rounded-2xl p-6 shadow">
          <h2 className="text-xl font-bold mb-4">
            Overall Result
          </h2>

          <p className="text-3xl font-bold text-blue-600">
            {candidate.total_score}
          </p>

          <p className="mt-3 text-lg">
            Recommendation:
            <span className="font-bold ml-2">
              {candidate.recommendation}
            </span>
          </p>
        </div>

        <div className="bg-white rounded-2xl p-6 shadow">
          <h2 className="text-xl font-bold mb-4">
            Contact
          </h2>

          <p>Email: {candidate.email}</p>
          <p>Phone: {candidate.phone}</p>
        </div>

      </div>
    
      <div className="mt-8 bg-white rounded-2xl p-6 shadow">

        <h2 className="text-2xl font-bold mb-6">
          Rubric Scores
        </h2>

        <div className="space-y-5">

          <div>
            <h3 className="font-semibold">
              Skills Match: {scores.skills_score}/10
            </h3>
            <p className="text-gray-600">
              {scores.skills_justification}
            </p>
          </div>

          <div>
            <h3 className="font-semibold">
              Experience: {scores.experience_score}/10
            </h3>
            <p className="text-gray-600">
              {scores.experience_justification}
            </p>
          </div>

          <div>
            <h3 className="font-semibold">
              Education: {scores.education_score}/10
            </h3>
            <p className="text-gray-600">
              {scores.education_justification}
            </p>
          </div>

          <div>
            <h3 className="font-semibold">
              Projects: {scores.projects_score}/10
            </h3>
            <p className="text-gray-600">
              {scores.projects_justification}
            </p>
          </div>

          <div>
            <h3 className="font-semibold">
              Communication: {scores.communication_score}/10
            </h3>
            <p className="text-gray-600">
              {scores.communication_justification}
            </p>
          </div>
        </div>
    </div>
    <div className="mt-8 bg-white rounded-2xl p-6 shadow">

  <h2 className="text-2xl font-bold mb-4">
    HR Override
  </h2>

  <select
    className="border p-3 rounded-xl w-full mb-4"
    value={overrideRecommendation}
    onChange={(e) => setOverrideRecommendation(e.target.value)}
  >
    <option value="">Select Recommendation</option>
    <option value="HIRE">HIRE</option>
    <option value="REVIEW">REVIEW</option>
    <option value="NO-HIRE">NO-HIRE</option>
  </select>

  <textarea
    className="border p-3 rounded-xl w-full mb-4"
    rows="4"
    placeholder="Reason for override..."
    value={overrideReason}
    onChange={(e) => setOverrideReason(e.target.value)}
  />

  <button
    onClick={submitOverride}
    className="bg-blue-600 text-white px-6 py-3 rounded-xl"
  >
    Submit Override
  </button>

</div>
        </div>

  );
}
