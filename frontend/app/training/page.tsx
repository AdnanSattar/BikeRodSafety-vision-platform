'use client'

import { useState } from 'react'
import { AlertCircle, Copy, Check } from 'lucide-react'
import { PageHeader } from '@/components/layout'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { JobList, TrainingForm } from '@/components/training'
import {
  useTrainingJobs,
  useTriggerTraining,
  useCancelTraining,
  useGenerateTrainingCommand,
} from '@/lib/hooks'
import type { TrainingConfig } from '@/lib/types'

export default function TrainingPage() {
  const [generatedCommand, setGeneratedCommand] = useState<string | null>(null)
  const [commandCopied, setCommandCopied] = useState(false)

  const { data: jobs, isLoading: jobsLoading, error: jobsError } = useTrainingJobs()
  const triggerMutation = useTriggerTraining()
  const cancelMutation = useCancelTraining()
  const generateCommandMutation = useGenerateTrainingCommand()

  const handleSubmitTraining = async (config: TrainingConfig, datasetPath: string) => {
    try {
      await triggerMutation.mutateAsync({
        dataset_path: datasetPath,
        config,
      })
    } catch (error) {
      // Error handling is done via the mutation's error state
    }
  }

  const handleGenerateCommand = async (config: TrainingConfig, datasetPath: string) => {
    try {
      const result = await generateCommandMutation.mutateAsync({
        dataset_path: datasetPath,
        config,
      })
      setGeneratedCommand(result.command)
      setCommandCopied(false)
    } catch (error) {
      // Error handling
    }
  }

  const handleCancelJob = async (jobId: string) => {
    await cancelMutation.mutateAsync(jobId)
  }

  const handleCopyCommand = () => {
    if (generatedCommand) {
      navigator.clipboard.writeText(generatedCommand)
      setCommandCopied(true)
      setTimeout(() => setCommandCopied(false), 2000)
    }
  }

  return (
    <>
      <PageHeader
        title="Training"
        description="Configure and monitor model training jobs"
      />

      {/* Error Alert */}
      {(triggerMutation.error || jobsError) && (
        <Alert variant="destructive" className="mb-6">
          <AlertCircle className="h-4 w-4" />
          <AlertTitle>Error</AlertTitle>
          <AlertDescription>
            {triggerMutation.error?.message || 'Failed to load training jobs'}
          </AlertDescription>
        </Alert>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        {/* Training Configuration */}
        <Card>
          <CardHeader>
            <CardTitle>Training Configuration</CardTitle>
            <CardDescription>
              Configure hyperparameters for a new training job
            </CardDescription>
          </CardHeader>
          <CardContent>
            <TrainingForm
              onSubmit={handleSubmitTraining}
              onGenerateCommand={handleGenerateCommand}
              isSubmitting={triggerMutation.isPending}
            />
          </CardContent>
        </Card>

        {/* Training Jobs */}
        <Card>
          <CardHeader>
            <CardTitle>Training Jobs</CardTitle>
            <CardDescription>
              Active and completed training jobs
            </CardDescription>
          </CardHeader>
          <CardContent>
            <JobList
              jobs={jobs}
              isLoading={jobsLoading}
              onCancel={handleCancelJob}
            />
          </CardContent>
        </Card>
      </div>

      {/* Generated Command */}
      {generatedCommand && (
        <Card className="mt-6">
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span>Generated CLI Command</span>
              <Button
                variant="outline"
                size="sm"
                onClick={handleCopyCommand}
              >
                {commandCopied ? (
                  <>
                    <Check className="mr-2 h-4 w-4" />
                    Copied
                  </>
                ) : (
                  <>
                    <Copy className="mr-2 h-4 w-4" />
                    Copy
                  </>
                )}
              </Button>
            </CardTitle>
            <CardDescription>
              Run this command in your terminal to start training
            </CardDescription>
          </CardHeader>
          <CardContent>
            <pre className="rounded-md bg-muted p-4 overflow-x-auto text-sm font-mono">
              {generatedCommand}
            </pre>
          </CardContent>
        </Card>
      )}
    </>
  )
}
