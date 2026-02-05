'use client'

import { Clock, Target, Maximize } from 'lucide-react'
import { formatMs } from '@/lib/utils/format'
import type { DetectionResponse } from '@/lib/types'

interface InferenceStatsProps {
  result: DetectionResponse | null
}

export function InferenceStats({ result }: InferenceStatsProps) {
  if (!result) {
    return (
      <div className="grid grid-cols-3 gap-4">
        <StatCard
          icon={Target}
          label="Detections"
          value="-"
        />
        <StatCard
          icon={Clock}
          label="Inference Time"
          value="-"
        />
        <StatCard
          icon={Maximize}
          label="Image Size"
          value="-"
        />
      </div>
    )
  }

  return (
    <div className="grid grid-cols-3 gap-4">
      <StatCard
        icon={Target}
        label="Detections"
        value={result.detections.length.toString()}
      />
      <StatCard
        icon={Clock}
        label="Inference Time"
        value={formatMs(result.inference_time_ms)}
      />
      <StatCard
        icon={Maximize}
        label="Image Size"
        value={`${result.image_width}x${result.image_height}`}
      />
    </div>
  )
}

function StatCard({
  icon: Icon,
  label,
  value,
}: {
  icon: React.ElementType
  label: string
  value: string
}) {
  return (
    <div className="flex items-center gap-3 rounded-md border p-3">
      <Icon className="h-4 w-4 text-muted-foreground" />
      <div>
        <p className="text-xs text-muted-foreground">{label}</p>
        <p className="text-sm font-medium">{value}</p>
      </div>
    </div>
  )
}
