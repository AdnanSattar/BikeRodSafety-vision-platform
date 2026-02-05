'use client'

import { useState } from 'react'
import { Play, Terminal } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Slider } from '@/components/ui/slider'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import type { TrainingConfig, ModelBase, Optimizer } from '@/lib/types'

interface TrainingFormProps {
  onSubmit: (config: TrainingConfig, datasetPath: string) => void
  onGenerateCommand: (config: TrainingConfig, datasetPath: string) => void
  isSubmitting: boolean
}

const defaultConfig: TrainingConfig = {
  model_base: 'yolov8n',
  epochs: 100,
  batch_size: 4,
  image_size: 640,
  learning_rate: 0.0005,
  optimizer: 'AdamW',
  patience: 50,
  mosaic: 0.4,
  mixup: 0.0,
  amp: false,
  cos_lr: true,
}

export function TrainingForm({
  onSubmit,
  onGenerateCommand,
  isSubmitting,
}: TrainingFormProps) {
  const [datasetPath, setDatasetPath] = useState('')
  const [config, setConfig] = useState<TrainingConfig>(defaultConfig)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onSubmit(config, datasetPath)
  }

  const updateConfig = <K extends keyof TrainingConfig>(
    key: K,
    value: TrainingConfig[K]
  ) => {
    setConfig((prev) => ({ ...prev, [key]: value }))
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Dataset Path */}
      <div className="space-y-2">
        <Label htmlFor="dataset">Dataset Path</Label>
        <Input
          id="dataset"
          placeholder="../bike-rod-dataset"
          value={datasetPath}
          onChange={(e) => setDatasetPath(e.target.value)}
          required
        />
        <p className="text-xs text-muted-foreground">
          Path to dataset directory containing data.yaml
        </p>
      </div>

      {/* Model Base */}
      <div className="space-y-2">
        <Label>Base Model</Label>
        <Select
          value={config.model_base}
          onValueChange={(v) => updateConfig('model_base', v as ModelBase)}
        >
          <SelectTrigger>
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="yolov8n">YOLOv8n (Nano)</SelectItem>
            <SelectItem value="yolov8s">YOLOv8s (Small)</SelectItem>
            <SelectItem value="yolov8m">YOLOv8m (Medium)</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Epochs */}
      <div className="space-y-2">
        <div className="flex justify-between">
          <Label>Epochs</Label>
          <span className="text-sm text-muted-foreground">{config.epochs}</span>
        </div>
        <Slider
          min={10}
          max={300}
          step={10}
          value={[config.epochs]}
          onValueChange={([v]) => updateConfig('epochs', v)}
        />
      </div>

      {/* Batch Size */}
      <div className="space-y-2">
        <div className="flex justify-between">
          <Label>Batch Size</Label>
          <span className="text-sm text-muted-foreground">{config.batch_size}</span>
        </div>
        <Slider
          min={1}
          max={16}
          step={1}
          value={[config.batch_size]}
          onValueChange={([v]) => updateConfig('batch_size', v)}
        />
      </div>

      {/* Learning Rate */}
      <div className="space-y-2">
        <div className="flex justify-between">
          <Label>Learning Rate</Label>
          <span className="text-sm font-mono text-muted-foreground">
            {config.learning_rate.toFixed(4)}
          </span>
        </div>
        <Slider
          min={0.0001}
          max={0.01}
          step={0.0001}
          value={[config.learning_rate]}
          onValueChange={([v]) => updateConfig('learning_rate', v)}
        />
      </div>

      {/* Optimizer */}
      <div className="space-y-2">
        <Label>Optimizer</Label>
        <Select
          value={config.optimizer}
          onValueChange={(v) => updateConfig('optimizer', v as Optimizer)}
        >
          <SelectTrigger>
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="AdamW">AdamW</SelectItem>
            <SelectItem value="Adam">Adam</SelectItem>
            <SelectItem value="SGD">SGD</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Patience */}
      <div className="space-y-2">
        <div className="flex justify-between">
          <Label>Early Stopping Patience</Label>
          <span className="text-sm text-muted-foreground">{config.patience}</span>
        </div>
        <Slider
          min={10}
          max={100}
          step={5}
          value={[config.patience]}
          onValueChange={([v]) => updateConfig('patience', v)}
        />
      </div>

      {/* Note about training */}
      <Alert>
        <Terminal className="h-4 w-4" />
        <AlertTitle>Training Note</AlertTitle>
        <AlertDescription>
          Training orchestration is not yet implemented in the backend.
          Use the &quot;Generate Command&quot; button to get a CLI command for manual execution.
        </AlertDescription>
      </Alert>

      {/* Actions */}
      <div className="flex gap-2">
        <Button
          type="submit"
          disabled={isSubmitting || !datasetPath}
          className="flex-1"
        >
          <Play className="mr-2 h-4 w-4" />
          Start Training
        </Button>
        <Button
          type="button"
          variant="outline"
          onClick={() => onGenerateCommand(config, datasetPath)}
          disabled={!datasetPath}
        >
          <Terminal className="mr-2 h-4 w-4" />
          Generate Command
        </Button>
      </div>
    </form>
  )
}
