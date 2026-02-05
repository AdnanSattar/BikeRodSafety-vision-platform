'use client'

import { Slider } from '@/components/ui/slider'
import { Label } from '@/components/ui/label'
import { Button } from '@/components/ui/button'
import { Play, RotateCcw, Loader2 } from 'lucide-react'
import { formatPercent } from '@/lib/utils/format'

interface InferenceControlsProps {
  confidenceThreshold: number
  iouThreshold: number
  onConfidenceChange: (value: number) => void
  onIouChange: (value: number) => void
  onRunInference: () => void
  onReset: () => void
  isProcessing: boolean
  canRun: boolean
}

export function InferenceControls({
  confidenceThreshold,
  iouThreshold,
  onConfidenceChange,
  onIouChange,
  onRunInference,
  onReset,
  isProcessing,
  canRun,
}: InferenceControlsProps) {
  return (
    <div className="space-y-6">
      {/* Confidence Threshold */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <Label htmlFor="confidence">Confidence Threshold</Label>
          <span className="text-sm font-mono text-muted-foreground">
            {formatPercent(confidenceThreshold)}
          </span>
        </div>
        <Slider
          id="confidence"
          min={0.05}
          max={0.95}
          step={0.05}
          value={[confidenceThreshold]}
          onValueChange={([value]) => onConfidenceChange(value)}
          disabled={isProcessing}
        />
        <p className="text-xs text-muted-foreground">
          Lower values detect more objects but may include false positives
        </p>
      </div>

      {/* IOU Threshold */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <Label htmlFor="iou">IOU Threshold</Label>
          <span className="text-sm font-mono text-muted-foreground">
            {formatPercent(iouThreshold)}
          </span>
        </div>
        <Slider
          id="iou"
          min={0.1}
          max={0.9}
          step={0.05}
          value={[iouThreshold]}
          onValueChange={([value]) => onIouChange(value)}
          disabled={isProcessing}
        />
        <p className="text-xs text-muted-foreground">
          Non-maximum suppression overlap threshold
        </p>
      </div>

      {/* Action Buttons */}
      <div className="flex gap-2 pt-2">
        <Button
          onClick={onRunInference}
          disabled={!canRun || isProcessing}
          className="flex-1"
        >
          {isProcessing ? (
            <>
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              Processing...
            </>
          ) : (
            <>
              <Play className="mr-2 h-4 w-4" />
              Run Inference
            </>
          )}
        </Button>
        <Button
          variant="outline"
          onClick={onReset}
          disabled={isProcessing}
        >
          <RotateCcw className="h-4 w-4" />
        </Button>
      </div>
    </div>
  )
}
