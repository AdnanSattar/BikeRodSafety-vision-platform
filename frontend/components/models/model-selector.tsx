'use client'

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'

interface Model {
  name: string
  path: string
  format: 'pt' | 'onnx'
}

interface ModelSelectorProps {
  models: Model[]
  selectedModel?: string
  onSelect: (path: string) => void
  disabled?: boolean
}

export function ModelSelector({
  models,
  selectedModel,
  onSelect,
  disabled,
}: ModelSelectorProps) {
  return (
    <Select
      value={selectedModel}
      onValueChange={onSelect}
      disabled={disabled}
    >
      <SelectTrigger>
        <SelectValue placeholder="Select a model" />
      </SelectTrigger>
      <SelectContent>
        {models.map((model) => (
          <SelectItem key={model.path} value={model.path}>
            {model.name} ({model.format.toUpperCase()})
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}
