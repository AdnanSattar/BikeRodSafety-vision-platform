'use client'

import { Target } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { formatConfidence } from '@/lib/utils/format'
import type { BoundingBox } from '@/lib/types'

interface DetectionListProps {
  detections: BoundingBox[]
}

function getConfidenceVariant(confidence: number): 'success' | 'warning' | 'destructive' {
  if (confidence >= 0.7) return 'success'
  if (confidence >= 0.4) return 'warning'
  return 'destructive'
}

export function DetectionList({ detections }: DetectionListProps) {
  if (detections.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-8 text-center">
        <Target className="h-8 w-8 text-muted-foreground/50" />
        <p className="mt-2 text-sm text-muted-foreground">
          No detections found
        </p>
        <p className="text-xs text-muted-foreground">
          Try lowering the confidence threshold
        </p>
      </div>
    )
  }

  return (
    <div className="space-y-2 custom-scrollbar max-h-[400px] overflow-y-auto pr-2">
      {detections.map((detection, index) => (
        <div
          key={index}
          className="flex items-center justify-between rounded-md border p-3 text-sm"
        >
          <div className="flex items-center gap-3">
            <div className="flex h-6 w-6 items-center justify-center rounded-full bg-primary/10 text-xs font-medium">
              {index + 1}
            </div>
            <div>
              <div className="font-medium">{detection.class_name}</div>
              <div className="text-xs text-muted-foreground">
                Box: ({Math.round(detection.x1)}, {Math.round(detection.y1)}) to ({Math.round(detection.x2)}, {Math.round(detection.y2)})
              </div>
            </div>
          </div>
          <Badge variant={getConfidenceVariant(detection.confidence)}>
            {formatConfidence(detection.confidence)}
          </Badge>
        </div>
      ))}
    </div>
  )
}
