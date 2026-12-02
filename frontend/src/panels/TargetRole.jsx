import React, { useEffect, useState } from 'react'
import { evaluate } from '../api.js'
import Callout from '../components/Callout.jsx'
import Roadmap from '../components/Roadmap.jsx'
import Combo from '../components/Combo.jsx'
import SkillPicker from '../components/SkillPicker.jsx'
import DropZone from '../components/DropZone.jsx'
import { Card, Empty, RankCards } from '../components/Ui.jsx'
import { ScoreRing, BreakdownBars, SkillRadar } from '../components/DataViz.jsx'

export default function TargetRole({ meta, parsed, onParsed }) {
  const [role, setRole] = useState('')
  const [education, setEducation] = useState('')
  const [specialization, setSpecialization] = useState('')
  const [interest, setInterest] = useState('')
  const [skills, setSkills] = useState([])
  const [result, setResult] = useState(null)
  const [notice, setNotice] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (!meta) return
    setRole((r) => r || meta.available_roles[0])
    setEducation((v) => v || meta.education_options[0])
    setSpecialization((v) => v || meta.specialization_options[0])
    setInterest((v) => v || meta.interest_options[0])
  }, [meta])

  useEffect(() => {
    if (!parsed) return
    if (parsed.education) setEducation(parsed.education)
    if (parsed.specialization) setSpecialization(parsed.specialization)
    if (parsed.interest) setInterest(parsed.interest)
    if (parsed.skills?.length) setSkills(parsed.skills)
  }, [parsed])

  const run = async () => {
    setBusy(true)
    setError(null)
    setNotice(null)
    try {
      const data = await evaluate({ education, specialization, interest, skills }, role)
      if (data.warning) {
        setResult(null)
        setNotice({ kind: 'warning', text: data.warning })
      } else {
        setResult(data)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  const severe = Boolean(result?.prerequisite_notice)
  const capable = (result?.alternatives || []).slice(0, 3)

  return (
    <>
      <div className="cols-form">
        <Card title="Candidate Profile & Target Role">
          <div className="grid-2">
            <Combo
              id="role"
              label="Target Role"
              options={meta?.available_roles || []}
              value={role}
              onChange={setRole}
              help="Desired position you want to evaluate against."
            />
            <Combo
              id="edu"
              label="Education Level"
              options={meta?.education_options || []}
              value={education}
              onChange={setEducation}
            />
            <Combo
              id="spec"
              label="Specialization / Major"
              options={meta?.specialization_options || []}
              value={specialization}
              onChange={setSpecialization}
            />
            <Combo
              id="int"
              label="Primary Interest"
              options={meta?.interest_options || []}
              value={interest}
              onChange={setInterest}
            />
          </div>

          <SkillPicker
            label="Current Skills & Tooling"
            options={meta?.known_skills || []}
            value={skills}
            onChange={setSkills}
            placeholder="Select all known skills..."
          />

          <button type="button" className="btn btn-primary btn-block" onClick={run} disabled={busy || !role}>
            {busy ? <span className="spinner" aria-hidden="true" /> : null}
            Evaluate Role Readiness
          </button>
        </Card>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--s3)' }}>
          <Card title="Quick Profile Import">
            <DropZone onParsed={onParsed} />
            {parsed?.message ? <Callout kind="success" text={parsed.message} /> : null}
          </Card>
        </div>
      </div>

      {notice ? <Callout kind={notice.kind} text={notice.text} /> : null}
      {error ? <Callout kind="error" text={`Prediction failed: ${error}`} /> : null}

      {result ? (
        <>
          <div className="cols-result">
            <Card className="span-4" title={`Readiness Score: ${result.target_role}`} hint="Weighted index: 50% Skill Alignment + 25% Degree Level + 25% Model Class Probability">
              <div className="score-wrap">
                <ScoreRing value={result.score} kind={result.verdict?.kind} />
              </div>
              <BreakdownBars breakdown={result.breakdown} />
            </Card>

            <div className="span-8" style={{ display: 'flex', flexDirection: 'column', gap: 'var(--s3)' }}>
              <Callout kind={result.verdict?.kind} text={result.verdict?.text} />

              {result.diagnostics ? (
                <Card title="Academic Eligibility Diagnostics">
                  <div className="grid-2">
                    <Callout kind={result.diagnostics.degree.kind} text={result.diagnostics.degree.text} />
                    <Callout
                      kind={result.diagnostics.specialization.kind}
                      text={result.diagnostics.specialization.text}
                    />
                  </div>
                </Card>
              ) : null}

              {result.prerequisite_notice ? (
                <Callout kind={result.prerequisite_notice.kind} text={result.prerequisite_notice.text} />
              ) : null}
            </div>
          </div>

          {!severe ? (
            <Card title="Skill Diagnostics">
              <div className="cols-result">
                <div className="span-8" style={{ display: 'flex', flexDirection: 'column', gap: 'var(--s2)' }}>
                  <div className="grid-2">
                    <div>
                      <p className="card-hint">Acquired Benchmark Skills</p>
                      {result.skills.matched.length ? (
                        <div className="chips">
                          {result.skills.matched.map((s) => (
                            <span className="chip ok" key={s}>
                              ✓ {s}
                            </span>
                          ))}
                        </div>
                      ) : (
                        <p className="card-hint">No direct overlap with core benchmark requirements.</p>
                      )}
                      {result.skills.other.length ? (
                        <p className="card-hint">Additional Skills: {result.skills.other.join(', ')}</p>
                      ) : null}
                    </div>
                    <div>
                      <p className="card-hint">Identified Skill Gaps (High Priority)</p>
                      {result.skills.missing.length ? (
                        <div className="chips">
                          {result.skills.missing.slice(0, 5).map((s) => (
                            <span className="chip gap" key={s}>
                              ✕ {s}
                            </span>
                          ))}
                          {result.skills.missing.slice(5, 8).map((s) => (
                            <span className="chip nice" key={s}>
                              {s}
                            </span>
                          ))}
                        </div>
                      ) : (
                        <p className="card-hint">All primary competencies satisfied.</p>
                      )}
                    </div>
                  </div>

                  {result.upskilling ? (
                    <details className="plan" id="upskilling">
                      <summary>Recommended Upskilling Plan</summary>
                      <Roadmap phases={result.upskilling} />
                    </details>
                  ) : null}
                </div>

                <div className="span-4">
                  <SkillRadar benchmark={result.skills.benchmark} matched={result.skills.matched} />
                </div>
              </div>
            </Card>
          ) : null}

          <Card
            title="Top 3 Roles You Are Capable Of"
            hint="Highest-probability career paths for this profile, ranked by the KNN classifier — independent of the target role above."
          >
            {capable.length ? (
              <RankCards items={capable} />
            ) : (
              <Empty>No capability ranking was returned for this profile.</Empty>
            )}
          </Card>
        </>
      ) : null}

      {!result && !notice && !busy ? (
        <Empty>Fill the profile on the left, or import a resume, then press Evaluate Role Readiness.</Empty>
      ) : null}
    </>
  )
}
