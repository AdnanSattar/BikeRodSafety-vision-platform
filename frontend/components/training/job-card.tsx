'use client'

import { Clock, CheckCircle2, XCircle, Loader2, AlertCircle } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { Button } from '@/components/ui/button'
import { formatDate, formatPercent } from '@/lib/utils/format'
import type { TrainingStatus, JobStatus } from '@/lib/types'

interface JobCardProps {
  job: TrainingStatus
  onCancel?: (jobId: string) => void
}

function getStatusIcon(status: JobStatus) {
  switch (status) {
    case 'completed':
      return <CheckCircle2 className="h-4 w-4 text-green-500" />
    case 'failed':
      return <XCircle className="h-4 w-4 text-red-500" />
    case 'cancelled':
      return <XCircle className="h-4 w-4 text-yellow-500" />
    case 'running':
      return <Loader2 className="h-4 w-4 animate-spin text-blue-500" />
    case 'pending':
    default:
      return <Clock className="h-4 w-4 text-muted-foreground" />
  }
}

function getStatusVariant(status: JobStatus): 'success' | 'warning' | 'destructive' | 'secondary' {
  switch (status) {
    case 'completed':
      return 'success'
    case 'failed':
      return 'destructive'
    case 'cancelled':
      return 'warning'
    case 'running':
      return 'secondary'
    case 'pending':
    default:
      return 'secondary'
  }
}

export function JobCard({ job, onCancel }: JobCardProps) {
  const isActive = job.status === 'running' || job.status === 'pending'

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium flex items-center gap-2">
          {getStatusIcon(job.status)}
          Job {job.job_id}
        </CardTitle>
        <Badge variant={getStatusVariant(job.status)}>
          {job.status}
        </Badge>
      </CardHeader>
      <CardContent>
        {/* Progress */}
        {isActive && (
          <div className="mb-4">
            <div className="flex justify-between text-sm mb-1">
              <span>Progress</span>
              <span>{formatPercent(job.progress / 100)}</span>
            </div>
            <Progress value={job.progress} />
            <p className="text-xs text-muted-foreground mt-1">
              Epoch {job.current_epoch} / {job.total_epochs}
            </p>
          </div>
        )}

        {/* Metrics */}
        {job.latest_metrics && (
          <div className="grid grid-cols-2 gap-2 text-sm mb-4">
            <div>
              <span className="text-muted-foreground">Precision:</span>{' '}
              <span className="font-medium">{formatPercent(job.latest_metrics.precision)}</span>
            </div>
            <div>
              <span className="text-muted-foreground">Recall:</span>{' '}
              <span className="font-medium">{formatPercent(job.latest_metrics.recall)}</span>
            </div>
            <div>
              <span className="text-muted-foreground">mAP@50:</span>{' '}
              <span className="font-medium">{formatPercent(job.latest_metrics.map50)}</span>
            </div>
            <div>
              <span className="text-muted-foreground">mAP@50-95:</span>{' '}
              <span className="font-medium">{formatPercent(job.latest_metrics.map50_95)}</span>
            </div>
          </div>
        )}

        {/* Timestamps */}
        <div className="text-xs text-muted-foreground space-y-1">
          {job.started_at && (
            <p>Started: {formatDate(job.started_at)}</p>
          )}
          {job.completed_at && (
            <p>Completed: {formatDate(job.completed_at)}</p>
          )}
        </div>

        {/* Error */}
        {job.error_message && (
          <div className="mt-3 flex items-start gap-2 text-sm text-destructive">
            <AlertCircle className="h-4 w-4 mt-0.5" />
            <span>{job.error_message}</span>
          </div>
        )}

        {/* Actions */}
        {isActive && onCancel && (
          <div className="mt-4">
            <Button
              variant="outline"
              size="sm"
              onClick={() => onCancel(job.job_id)}
            >
              Cancel Job
            </Button>
          </div>
        )}

        {/* Model path */}
        {job.model_path && (
          <div className="mt-3 text-xs">
            <span className="text-muted-foreground">Model:</span>{' '}
            <code className="font-mono">{job.model_path}</code>
          </div>
        )}
      </CardContent>
    </Card>
  )
}
