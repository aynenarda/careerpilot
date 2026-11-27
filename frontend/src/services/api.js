import { dashboardSummary } from './sampleData.js'

function sampleResponse(data) {
  return Promise.resolve(structuredClone(data))
}

export function getDashboardSummary() {
  return sampleResponse(dashboardSummary)
}
