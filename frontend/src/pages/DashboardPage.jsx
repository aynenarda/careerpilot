import { Link } from 'react-router-dom'
import {
  ArrowDown,
  ArrowRight,
  ArrowUp,
  Check,
  Circle,
  CircleAlert,
  CircleCheck,
  CircleDot,
  CircleX,
  FileText,
  FlaskConical,
  Languages,
  Mic,
  Minus,
} from 'lucide-react'
import EmptyState from '../components/EmptyState.jsx'
import PageHeader from '../components/PageHeader.jsx'
import Badge from '../components/ui/Badge.jsx'
import Button from '../components/ui/Button.jsx'
import Card from '../components/ui/Card.jsx'
import Meter from '../components/ui/Meter.jsx'
import Sparkline from '../components/ui/Sparkline.jsx'
import useApi from '../hooks/useApi.js'
import { getDashboardSummary } from '../services/api.js'
import './DashboardPage.css'

const dateFormat = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short' })
const listFormat = new Intl.ListFormat('en-GB', { style: 'long', type: 'conjunction' })

const SKILL_GROUPS = [
  { key: 'missing', label: 'Missing', tone: 'danger', icon: CircleX },
  { key: 'weak', label: 'Weak', tone: 'warning', icon: CircleAlert },
  { key: 'matched', label: 'Matched', tone: 'success', icon: CircleCheck },
]

const ROADMAP_STATUS = {
  done: { icon: CircleCheck, tone: 'success', label: 'Done' },
  current: { icon: CircleDot, tone: 'accent', label: 'In progress' },
  upcoming: { icon: Circle, tone: 'neutral', label: 'Planned' },
}

function formatDate(isoDate) {
  return dateFormat.format(new Date(`${isoDate}T12:00:00`))
}

function capitalize(text) {
  return text.charAt(0).toUpperCase() + text.slice(1)
}

function CardLink({ to, children }) {
  return (
    <Link to={to} className="card-link">
      {children}
      <ArrowRight size={14} aria-hidden="true" />
    </Link>
  )
}

function CvCard({ cv, targetRole }) {
  return (
    <Card eyebrow="Phase 1" title="CV analysis">
      <div className="dash-file">
        <span className="dash-file-icon">
          <FileText size={18} aria-hidden="true" />
        </span>
        <div className="dash-file-text">
          <p className="dash-file-name">{cv.fileName}</p>
          <p className="dash-muted">Uploaded on {formatDate(cv.uploadedAt)}</p>
        </div>
      </div>
      <ul className="dash-checklist">
        <li>
          <Check size={16} aria-hidden="true" />
          {capitalize(listFormat.format(cv.maskedFields))} masked
        </li>
        <li>
          <Check size={16} aria-hidden="true" />
          {cv.skillsFound} skills found, each with evidence
        </li>
        <li>
          <Check size={16} aria-hidden="true" />
          Compared with {targetRole.toLowerCase()} requirements
        </li>
      </ul>
      <Button to="/cv" className="dash-card-button">
        Upload new CV
      </Button>
    </Card>
  )
}

function ProfileCard({ profile }) {
  return (
    <Card eyebrow="Phase 1" title="Profile">
      <p className="dash-muted">No CV? Answer guided questions and get a CV with only what you enter.</p>
      <div className="dash-progress">
        <p className="dash-progress-label">
          <span>Completeness</span>
          <strong>{profile.completeness}%</strong>
        </p>
        <Meter value={profile.completeness} />
        <p className="dash-muted">Missing: {listFormat.format(profile.missingSections)}</p>
      </div>
      <Button to="/profile" className="dash-card-button">
        Complete profile
      </Button>
    </Card>
  )
}

function InterviewCard({ interview }) {
  return (
    <Card eyebrow="Phase 2" title="Mock interview" className="dash-interview-card">
      <p className="dash-muted">A voice interview with an avatar. It starts from the gaps you haven't closed yet.</p>
      <dl className="dash-facts">
        <div>
          <dt>Next focus</dt>
          <dd>{interview.nextFocus}</dd>
        </div>
        <div>
          <dt>Completed</dt>
          <dd>{interview.sessionsCompleted} sessions</dd>
        </div>
      </dl>
      <Button to="/interview" variant="primary" className="dash-card-button">
        <Mic size={16} aria-hidden="true" />
        Start interview
      </Button>
    </Card>
  )
}

function ScoreDelta({ trend }) {
  if (trend.length < 2) {
    return null
  }

  const delta = trend.at(-1).score - trend.at(-2).score
  const direction = delta > 0 ? 'up' : delta < 0 ? 'down' : 'flat'
  const Icon = { up: ArrowUp, down: ArrowDown, flat: Minus }[direction]

  return (
    <p className={`dash-delta is-${direction}`}>
      <Icon size={16} aria-hidden="true" />
      {delta > 0 ? `+${delta}` : delta} since last session
    </p>
  )
}

function ScoreCard({ assessment }) {
  const points = assessment.trend.map((entry) => ({ label: `Session ${entry.session}`, value: entry.score }))

  return (
    <Card eyebrow="Phase 3" title="Overall score" action={<CardLink to="/history">History</CardLink>}>
      <div>
        <p className="dash-hero">
          <span className="dash-hero-value">{assessment.overall}</span>
          <span className="dash-hero-max">/ 100</span>
        </p>
        <ScoreDelta trend={assessment.trend} />
      </div>
      <div className="dash-trend">
        <Sparkline label="Overall score by session" points={points} />
        <p className="dash-muted">
          From {points[0].value} to {points.at(-1).value} over {points.length} sessions
        </p>
      </div>
    </Card>
  )
}

function AssessmentCard({ assessment }) {
  return (
    <Card eyebrow="Phase 3" title="Last assessment" action={<CardLink to="/report">View report</CardLink>}>
      <p className="dash-muted">
        Session {assessment.session} · {formatDate(assessment.date)}
      </p>
      <ul className="dash-meters">
        {assessment.subScores.map((score) => (
          <li key={score.id} className="dash-meter-row" tabIndex={0} aria-describedby={`basis-${score.id}`}>
            <span className="dash-meter-label">{score.label}</span>
            <Meter value={score.value} />
            <span className="dash-meter-value">{score.value}</span>
            <span id={`basis-${score.id}`} role="tooltip" className="dash-tooltip">
              <strong>{score.value} / 100</strong>
              <span>Based on {score.basis}</span>
            </span>
          </li>
        ))}
      </ul>
      <p className="dash-cefr">
        <Languages size={16} aria-hidden="true" />
        <span>English level</span>
        <Badge tone="accent">{assessment.englishLevel}</Badge>
        <span className="dash-muted">CEFR-aligned estimate</span>
      </p>
    </Card>
  )
}

function SkillsCard({ skills, targetRole }) {
  const total = SKILL_GROUPS.reduce((sum, group) => sum + skills[group.key].length, 0)

  return (
    <Card eyebrow="Phase 1" title="Skill gaps" action={<CardLink to="/skills">See all</CardLink>}>
      <p className="dash-muted">
        {skills.matched.length} of {total} skills matched for {targetRole.toLowerCase()}
      </p>
      <div className="dash-split" aria-hidden="true">
        {SKILL_GROUPS.filter((group) => skills[group.key].length > 0).map((group) => (
          <span
            key={group.key}
            className={`dash-split-part is-${group.tone}`}
            style={{ flex: `${skills[group.key].length} 1 0` }}
          />
        ))}
      </div>
      <div className="dash-skill-groups">
        {SKILL_GROUPS.map(({ key, label, tone, icon: Icon }) => (
          <div key={key}>
            <p className={`dash-skill-label is-${tone}`}>
              <Icon size={16} aria-hidden="true" />
              {label}
              <span className="dash-count">{skills[key].length}</span>
            </p>
            <ul className="dash-chips">
              {skills[key].map((skill) => (
                <li key={skill} className={`dash-chip is-${tone}`}>
                  {skill}
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </Card>
  )
}

function RoadmapCard({ roadmap }) {
  const current = roadmap.find((item) => item.status === 'current')

  return (
    <Card
      eyebrow="Phase 4"
      title={`Your ${roadmap.length}-week roadmap`}
      action={<CardLink to="/roadmap">Open roadmap</CardLink>}
    >
      <p className="dash-muted">
        {current ? `Week ${current.week} of ${roadmap.length}` : `${roadmap.length} weeks`} · built from your skill gaps
      </p>
      <ol className="dash-steps">
        {roadmap.map((item) => {
          const status = ROADMAP_STATUS[item.status]
          const Icon = status.icon
          return (
            <li key={item.week} className={`dash-step is-${item.status}`}>
              <Icon size={20} className="dash-step-icon" aria-hidden="true" />
              <div>
                <p className="dash-step-title">
                  Week {item.week} · {item.title}
                </p>
                <p className="dash-muted">Skill gap: {item.skill}</p>
              </div>
              <Badge tone={status.tone}>{status.label}</Badge>
            </li>
          )
        })}
      </ol>
    </Card>
  )
}

function DashboardPage() {
  const { status, data } = useApi(getDashboardSummary)

  if (status === 'error') {
    return (
      <>
        <PageHeader eyebrow="Overview" title="Dashboard" />
        <EmptyState
          icon={CircleAlert}
          title="Couldn't load your dashboard"
          description="Refresh the page to try again."
        />
      </>
    )
  }

  if (!data) {
    return <PageHeader eyebrow="Overview" title="Dashboard" description="Loading your progress…" />
  }

  const { candidate, cv, profile, interview, assessment, skills, roadmap } = data

  return (
    <>
      <PageHeader
        eyebrow="Overview"
        title={`Welcome back, ${candidate.firstName}`}
        description={`Target role: ${candidate.targetRole} · ${candidate.level}`}
        actions={
          <>
            <Badge tone="warning" icon={FlaskConical}>
              Sample data
            </Badge>
            <Button to="/skills">Change role</Button>
          </>
        }
      />

      <div className="dash-grid dash-grid-actions">
        <CvCard cv={cv} targetRole={candidate.targetRole} />
        <ProfileCard profile={profile} />
        <InterviewCard interview={interview} />
      </div>

      <div className="dash-grid dash-grid-scores">
        <ScoreCard assessment={assessment} />
        <AssessmentCard assessment={assessment} />
      </div>

      <div className="dash-grid dash-grid-details">
        <SkillsCard skills={skills} targetRole={candidate.targetRole} />
        <RoadmapCard roadmap={roadmap} />
      </div>
    </>
  )
}

export default DashboardPage
