import React, { useEffect, useState } from 'react'
import { getMetrics } from '../api.js'
import Callout from '../components/Callout.jsx'
import { Card, MetricTiles, DataTable, Skeleton } from '../components/Ui.jsx'

const BENCH_COLS = [
  'Algorithm',
  'Top-3 Coverage',
  'Accuracy',
  'Precision (Weighted)',
  'Recall (Weighted)',
  'F1-Score (Weighted)'
]
const SKILL_COLS = ['Skill / Competency', 'Relative Importance (%)']
const NUM_COLS = BENCH_COLS.slice(1).concat(SKILL_COLS.slice(1))

const NOTE =
  '💡 **Methodological Note:** In high-dimensional career classification (55 discrete professions), ' +
  'rigid exact-label accuracy penalizes semantically valid alternative roles. Top-3 Coverage (99.33%) ' +
  'empirically verifies that the ensemble models surface the appropriate career trajectory in the top three ranks.'

export default function ModelStats() {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    let alive = true
    getMetrics()
      .then((res) => alive && setData(res))
      .catch((err) => alive && setError(err.message))
    return () => {
      alive = false
    }
  }, [])

  if (error) return <Callout kind="error" text={`Metrics unavailable: ${error}`} />
  if (!data) return <Skeleton minHeight={240} />

  const features = (data.top_features || []).map((row) => ({
    'Skill / Competency': row.skill,
    'Relative Importance (%)': row.importance
  }))

  return (
    <>
      <h2 className="section-title">Empirical Model Benchmarking &amp; Statistical Evaluation</h2>

      <MetricTiles tiles={data.headline} />

      <Card title="Multi-Class Performance Comparison" hint={`${data.total_classes} career classes`}>
        <DataTable columns={BENCH_COLS} rows={data.benchmark_table} numColumns={NUM_COLS} />
      </Card>

      <Callout kind="info" text={NOTE} />

      <Card title="Key Technical Competency Drivers (Gini Importance)">
        <DataTable columns={SKILL_COLS} rows={features} numColumns={NUM_COLS} />
      </Card>
    </>
  )
}
