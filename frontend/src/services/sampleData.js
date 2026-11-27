export const dashboardSummary = {
  candidate: {
    firstName: 'Deniz',
    targetRole: 'Backend developer',
    level: 'Junior',
  },
  cv: {
    fileName: 'cv-2026.pdf',
    uploadedAt: '2026-11-20',
    maskedFields: ['name', 'contact details', 'address'],
    skillsFound: 12,
  },
  profile: {
    completeness: 80,
    missingSections: ['languages', 'projects'],
  },
  interview: {
    sessionsCompleted: 4,
    nextFocus: 'Authentication',
  },
  assessment: {
    session: 4,
    date: '2026-11-25',
    overall: 72,
    englishLevel: 'B2',
    trend: [
      { session: 1, score: 58 },
      { session: 2, score: 63 },
      { session: 3, score: 66 },
      { session: 4, score: 72 },
    ],
    subScores: [
      {
        id: 'technical',
        label: 'Technical accuracy',
        value: 78,
        basis: 'technical errors found by the answer rubric',
      },
      {
        id: 'structure',
        label: 'Answer structure',
        value: 70,
        basis: 'the STAR rubric: situation, task, action, result',
      },
      {
        id: 'fluency',
        label: 'Speech fluency',
        value: 66,
        basis: 'speech rate, long pauses and filler words',
      },
      {
        id: 'presentation',
        label: 'Presentation',
        value: 74,
        basis: 'facing the camera, head movement and posture',
      },
    ],
  },
  skills: {
    missing: ['Docker', 'Cloud basics'],
    weak: ['Authentication'],
    matched: ['Python', 'SQL', 'Git', 'REST APIs', 'Unit testing'],
  },
  roadmap: [
    { week: 1, title: 'Unit testing with pytest', skill: 'Unit testing', status: 'done' },
    { week: 2, title: 'Authentication and tokens', skill: 'Authentication', status: 'current' },
    { week: 3, title: 'Docker basics', skill: 'Docker', status: 'upcoming' },
    { week: 4, title: 'Cloud basics', skill: 'Cloud basics', status: 'upcoming' },
  ],
}
