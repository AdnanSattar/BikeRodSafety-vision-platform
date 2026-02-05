'use client'

import { Inbox } from 'lucide-react'
import { JobCard } from './job-card'
import { Skeleton } from '@/components/ui/skeleton'
import type { TrainingStatus } from '@/lib/types'

interface JobListProps {
  jobs: TrainingStatus[] | undefined
  isLoading: boolean
  onCancel?: (jobId: string) => void
}

export function JobList({ jobs, isLoading, onCancel }: JobListProps) {
  if (isLoading) {
    return (
      <div className="space-y-4">
        {[1, 2, 3].map((i) => (
          <Skeleton key={i} className="h-48 w-full" />
        ))}
      </div>
    )
  }

  if (!jobs || jobs.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-12 text-center">
        <Inbox className="h-12 w-12 text-muted-foreground/50" />
        <h3 className="mt-4 text-lg font-medium">No training jobs</h3>
        <p className="mt-1 text-sm text-muted-foreground">
          Training jobs will appear here once triggered
        </p>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      {jobs.map((job) => (
        <JobCard key={job.job_id} job={job} onCancel={onCancel} />
      ))}
    </div>
  )
}
