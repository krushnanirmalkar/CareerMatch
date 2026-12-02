import React, { useEffect, useState } from 'react'
import { discover } from '../api.js'
import Callout from '../components/Callout.jsx'
import Combo from '../components/Combo.jsx'
import SkillPicker from '../components/SkillPicker.jsx'
import { Card, Empty, RankCards } from '../components/Ui.jsx'

export default function CareerDiscovery({ meta, parsed }) {
  const [education, setEducation] = useState('')
  const [specialization, setSpecialization] = useState('')
  const [interest, setInterest] = useState('')
  const [skills, setSkills] = useState([])
  const [recs, setRecs] = useState(null)
  const [notice, setNotice] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (!meta) return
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
      const data = await discover({ education, specialization, interest, skills })
      if (data.warning) {
        setRecs(null)
        setNotice({ kind: 'warning', text: data.warning })
      } else {
        setRecs(data.recommendations)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <Card title="Peer Profile Career Discovery" hint="Instance-based recommendation engine matching your attributes against verified student and professional trajectories.">
        <div className="grid-2">
          <Combo
            id="exp-edu"
            label="Education"
            options={meta?.education_options || []}
            value={education}
            onChange={setEducation}
          />
          <Combo
            id="exp-int"
            label="Interest"
            options={meta?.interest_options || []}
            value={interest}
            onChange={setInterest}
          />
          <Combo
            id="exp-spec"
            label="Specialization"
            options={meta?.specialization_options || []}
            value={specialization}
            onChange={setSpecialization}
          />
          <SkillPicker label="Skills" options={meta?.known_skills || []} value={skills} onChange={setSkills} />
        </div>

        <button type="button" className="btn btn-primary" onClick={run} disabled={busy}>
          {busy ? <span className="spinner" aria-hidden="true" /> : null}
          Discover Matching Roles
        </button>
      </Card>

      {notice ? <Callout kind={notice.kind} text={notice.text} /> : null}
      {error ? <Callout kind="error" text={`Recommendation failed: ${error}`} /> : null}

      {recs ? (
        recs.length ? (
          <RankCards items={recs} suffix="%" meta="KNN Confidence" />
        ) : (
          <Empty>No matching roles returned for this profile.</Empty>
        )
      ) : (
        !busy && <Empty>Set the profile above and press Discover Matching Roles.</Empty>
      )}
    </>
  )
}
