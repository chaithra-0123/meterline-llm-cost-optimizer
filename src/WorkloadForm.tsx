
import { useEffect, useState, type FormEvent } from 'react'
import './WorkloadForm.css'

type AIModel = {
    id: string
    name: string
    provider: string
    input: number
    output: number
    tier: string
}

type Workload = {
    id: number
    provider: string
    model: string
    requests: string
    inputTokens: string
    outputTokens: string
    taskType: string
    quality: string
    repeatedInput: string
    batchProcessing: string
    batchEligiblePercentage: string
}

type Recommendation = {
    name: string
    reason: string
    provider: string
    tier: string
    monthlyCost: number
}

type WorkloadLineResult = {
    id: number
    provider: string
    model: string
    taskType: string
    currentCost: number
    optimizedCost: number
    savings: number
    recommendation: string
    reason: string
}

type CostResults = {
    current: number
    optimized: number
    monthlySavings: number
    annualSavings: number
    cacheSavings: number
    modelSavings: number
    batchSavings: number
    capacitySavings: number
    routingSavings: number
    recommendedModels: Recommendation[]
    reasons: string[]
    lineResults: WorkloadLineResult[]
}
const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8001'

function createWorkload(id: number): Workload {
    return {
        id,
        provider: '',
        model: '',
        requests: '',
        inputTokens: '',
        outputTokens: '',
        taskType: '',
        quality: '',
        repeatedInput: '',
        batchProcessing: 'no',
        batchEligiblePercentage: ''
    }
}
function WorkloadForm() {


    const [workloads, setWorkloads] = useState<Workload[]>([
        createWorkload(1)

    ])


    const [nextId, setNextId] = useState(() =>
        Math.max(1, ...workloads.map((item) => item.id)) + 1
    )

    const [availableModels, setAvailableModels] = useState<AIModel[]>([])
    const [modelError, setModelError] = useState('')
    const [aiDescription, setAiDescription] = useState('')
    const [isExtracting, setIsExtracting] = useState(false)
    const [intakeMessage, setIntakeMessage] = useState('')
    const [inferredFields, setInferredFields] = useState<string[]>([])
    const [isSubmitting, setIsSubmitting] = useState(false)

    const [submitMessage, setSubmitMessage] = useState('')
    const [toastMessage, setToastMessage] = useState('')
    const [toastType, setToastType] = useState<'success' | 'error'>('success')

    const [shareUrl, setShareUrl] = useState('')
    const [reportId, setReportId] = useState('')

    const [leadEmail, setLeadEmail] = useState('')
    const [leadCompany, setLeadCompany] = useState('')
    const [leadRole, setLeadRole] = useState('')
    const [leadSpend, setLeadSpend] = useState('')
    const [leadMessage, setLeadMessage] = useState('')
    const [isSavingLead, setIsSavingLead] = useState(false)

    const [costResults, setCostResults] = useState<CostResults | null>(null)

    useEffect(() => {
        fetch(`${API_BASE}/models`)
            .then(async (response) => {
                if (!response.ok) {
                    throw new Error('Could not load the model catalogue.')
                }
                return response.json()
            })
            .then((data) => {
                const models = Array.isArray(data.models) ? data.models : []
                setAvailableModels(models)
                setModelError(models.length ? '' : 'No models were returned by the backend.')
            })
            .catch((error) => {
                setModelError(error instanceof Error ? error.message : 'Model loading failed.')
            })
    }, [])


    function addWorkload() {
        setWorkloads((current) => [...current, createWorkload(nextId)])
        setNextId((current) => current + 1)
    }

    function removeWorkload(id: number) {
        setWorkloads((current) =>
            current.filter((workload) => workload.id !== id)
        )
    }

    function updateWorkload(
        id: number,
        field: keyof Omit<Workload, 'id'>,
        value: string
    ) {
        setWorkloads((current) =>
            current.map((workload) =>
                workload.id === id
                    ? { ...workload, [field]: value }
                    : workload
            )
        )
        setInferredFields((current) => current.filter((name) => name !== field))
    }

    async function handleAIIntake() {
        if (aiDescription.trim().length < 10) {
            setIntakeMessage('Please enter at least 10 characters.')
            return
        }

        setIsExtracting(true)
        setIntakeMessage('')

        try {
            const response = await fetch(`${API_BASE}/ai/intake`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    description: aiDescription,
                }),
            })

            const data = await response.json()

            if (!response.ok) {
                throw new Error(data.detail || 'Could not extract workload.')
            }

            const extracted = data.workload
            const providerName = String(extracted.provider || '')
                .trim()
                .toLowerCase()

            const providerMap: Record<string, string> = {
                openai: 'openai',
                anthropic: 'anthropic',
                gemini: 'google',
                google: 'google',
                'google gemini': 'google',
                mistral: 'mistral',
                deepseek: 'deepseek',
                groq: 'groq',
                together: 'together',
                'together ai': 'together',
            }

            const provider = providerMap[providerName] || ''

            const extractedModel = typeof extracted.model === 'string'
                ? extracted.model.trim().toLowerCase()
                : ''

            const matchingModel = extractedModel
                ? availableModels.find((model) =>
                    model.provider === provider &&
                    (
                        model.id.toLowerCase().includes(extractedModel) ||
                        model.name.toLowerCase().includes(extractedModel)
                    )
                )
                : undefined

            const description = aiDescription.toLowerCase()

            const taskAliases: Record<string, string> = {
                coding: 'code',
                code_generation: 'code',
                customer_support: 'chat',
                content_generation: 'chat',
                data_extraction: 'classification',
                extraction: 'classification',
                qa: 'rag',
                'customer support': 'chat',
            }

            const extractedTask = typeof extracted.task_type === 'string'
                ? extracted.task_type.toLowerCase()
                : ''

            const taskType =
                taskAliases[extractedTask] ||
                (
                    ['chat', 'classification', 'summarization', 'code', 'rag', 'agentic'].includes(extractedTask)
                        ? extractedTask
                        : description.includes('code') ? 'code'
                            : description.includes('summar') ? 'summarization'
                                : description.includes('classif') ? 'classification'
                                    : description.includes('rag') ? 'rag'
                                        : description.includes('agent') ? 'agentic'
                                            : description.includes('chat') ? 'chat'
                                                : ''
                )

            const extractedFieldMap: Record<string, string> = {
                provider: 'provider',
                model: 'model',
                monthly_requests: 'requests',
                avg_input_tokens: 'inputTokens',
                avg_output_tokens: 'outputTokens',
                task_type: 'taskType',
                quality: 'quality',
                repeated_input_share: 'repeatedInput',
                batch_eligible_percentage: 'batchEligiblePercentage',
            }

            setInferredFields(
                Object.entries(extractedFieldMap)
                    .filter(([sourceKey]) =>
                        extracted[sourceKey] !== null &&
                        extracted[sourceKey] !== undefined &&
                        extracted[sourceKey] !== ''
                    )
                    .map(([, fieldName]) => fieldName)
            )

            setWorkloads((current) =>
                current.map((workload, index) =>
                    index === 0
                        ? {
                            ...workload,
                            provider,
                            model: matchingModel?.id || '',
                            requests: extracted.monthly_requests?.toString() || '',
                            inputTokens: extracted.avg_input_tokens?.toString() || '',
                            outputTokens: extracted.avg_output_tokens?.toString() || '',
                            taskType,
                            quality: extracted.quality || '',
                            repeatedInput:
                                extracted.repeated_input_share?.toString() || '0',
                            batchProcessing: 'no',
                            batchEligiblePercentage:
                                extracted.batch_eligible_percentage?.toString() || '',
                        }
                        : workload
                )
            )

            setIntakeMessage(
                data.mode === 'local_fallback'
                    ? 'AI intake was unavailable, so a basic local extraction was used. Please review every field and complete missing values.'
                    : 'Workload details extracted. Please review and complete any missing fields.'
            )
        } catch (error) {
            setIntakeMessage(
                error instanceof Error ? error.message : 'Extraction failed.'
            )
        } finally {
            setIsExtracting(false)
        }
    }

    function getRecommendations(optimization: any): Recommendation[] {
        const topThree = optimization.top_three_models

        if (Array.isArray(topThree) && topThree.length > 0) {
            return topThree.slice(0, 3).map((item: any) => ({
                name: item.name || item.model || item.id || 'Recommended model',
                reason: item.reason || item.explanation || '',
                provider: item.provider || 'Not specified',
                tier: item.tier || 'Not specified',
                monthlyCost: Number(item.monthly_cost || 0),
            }))
        }

        return [{
            name: optimization.recommended_model || 'No recommendation available',
            reason: optimization.reason || '',
            provider: 'Not specified',
            tier: 'Not specified',
            monthlyCost: Number(optimization.optimized_monthly_cost || 0),
        }]
    }


    function showToast(
        message: string,
        type: 'success' | 'error' = 'success'
    ) {
        setToastMessage(message)
        setToastType(type)
    }

    async function handleCopyLink() {
        try {
            await navigator.clipboard.writeText(shareUrl)
            showToast('Report link copied successfully!')
        } catch {
            showToast('Unable to copy the link. Please copy it manually.', 'error')
        }
    }

    async function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault()

        setIsSubmitting(true)
        setSubmitMessage('')
        setCostResults(null)
        setShareUrl('')
        setReportId('')

        try {
            let totalCurrentCost = 0
            let totalOptimizedCost = 0
            let totalMonthlySavings = 0
            let totalAnnualSavings = 0
            let totalCacheSavings = 0
            let totalModelSavings = 0
            let totalBatchSavings = 0
            let totalCapacitySavings = 0
            let totalRoutingSavings = 0

            const recommendedModels: Recommendation[] = []
            const reasons: string[] = []
            const lineResults: WorkloadLineResult[] = []

            for (const workload of workloads) {
                const { id, ...validated_data } = workload

                const response = await fetch(`${API_BASE}/workloads`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        ...validated_data,
                        requests: Number(validated_data.requests),
                        inputTokens: Number(validated_data.inputTokens),
                        outputTokens: Number(validated_data.outputTokens),
                        repeatedInput: Number(validated_data.repeatedInput),
                        batchEligiblePercentage: Number(
                            validated_data.batchEligiblePercentage || 0
                        ),
                    }),
                })

                const result = await response.json()

                if (!response.ok) {
                    throw new Error(
                        typeof result.detail === 'string'
                            ? result.detail
                            : 'Failed to analyze a workload.'
                    )
                }

                const optimization = result.optimization

                totalCurrentCost += Number(optimization.current_monthly_cost || 0)
                totalOptimizedCost += Number(optimization.optimized_monthly_cost || 0)
                totalMonthlySavings += Number(optimization.monthly_savings || 0)
                totalAnnualSavings += Number(optimization.annual_savings || 0)
                totalModelSavings += Number(optimization.model_savings || 0)
                totalCacheSavings += Number(optimization.cache_savings || 0)
                totalBatchSavings += Number(optimization.batch_savings || 0)
                totalCapacitySavings += Number(optimization.capacity_savings || 0)
                totalRoutingSavings += Number(optimization.routing_savings || 0)

                recommendedModels.push(...getRecommendations(optimization))
                reasons.push(optimization.reason || '')
                lineResults.push({
                    id: workload.id,
                    provider: workload.provider,
                    model: optimization.current_model || workload.model,
                    taskType: workload.taskType,
                    currentCost: Number(optimization.current_monthly_cost || 0),
                    optimizedCost: Number(optimization.optimized_monthly_cost || 0),
                    savings: Number(optimization.monthly_savings || 0),
                    recommendation: optimization.recommended_model || 'Keep current model',
                    reason: optimization.reason || 'No additional explanation provided.',
                })
            }

            const summary: CostResults = {
                current: totalCurrentCost,
                optimized: totalOptimizedCost,
                monthlySavings: totalMonthlySavings,
                annualSavings: totalAnnualSavings,
                cacheSavings: totalCacheSavings,
                modelSavings: totalModelSavings,
                batchSavings: totalBatchSavings,
                capacitySavings: totalCapacitySavings,
                routingSavings: totalRoutingSavings,
                recommendedModels,
                reasons,
                lineResults,
            }

            setCostResults(summary)

            const publicWorkloads = workloads.map(({ id, ...item }) => ({
                ...item,
                requests: Number(item.requests),
                inputTokens: Number(item.inputTokens),
                outputTokens: Number(item.outputTokens),
                repeatedInput: Number(item.repeatedInput),
            }))

            const reportResponse = await fetch(`${API_BASE}/reports`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    results: summary,
                    workloads: publicWorkloads,
                }),
            })

            const reportData = await reportResponse.json()

            if (!reportResponse.ok) {
                throw new Error(
                    reportData.detail || 'Analysis completed, but report creation failed.'
                )
            }

            setReportId(reportData.report_id)
            // alert(reportData.report_id)
            setShareUrl(`${API_BASE}${reportData.share_url}`)
            setSubmitMessage('Analysis completed and report saved successfully!')
            showToast('Your optimization report was generated successfully!')
        } catch (error) {
            setSubmitMessage(
                error
                    instanceof Error ? error.message : 'Something went wrong.'
            )
            showToast(
                error instanceof Error ? error.message : 'Something went wrong.',
                'error'
            )
        } finally {
            setIsSubmitting(false)
        }
    }

    async function handleLeadSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault()

        const company = leadCompany.trim()
        const role = leadRole.trim()

        if (company.length === 1) {
            showToast('Company name must contain at least 2 characters.', 'error')
            return
        }

        if (role.length === 1) {
            showToast('Job role must contain at least 2 characters.', 'error')
            return
        }

        if (!reportId) {
            setLeadMessage('Please generate a report first.')
            return
        }

        setIsSavingLead(true)
        setLeadMessage('')

        try {
            const response = await fetch(`${API_BASE}/leads`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    email: leadEmail,
                    company: company || undefined,
                    role: role || undefined,
                    report_id: reportId,
                    spend_band: leadSpend || undefined,

                }),
            })

            const data = await response.json()

            if (!response.ok) {
                throw new Error(data.detail || 'Could not save your details.')
            }

            setLeadMessage('Your details have been saved successfully!')
            setLeadEmail('')
            setLeadCompany('')
            setLeadRole('')
            setLeadSpend('')
        } catch (error) {
            setLeadMessage(
                error instanceof Error ? error.message : 'Something went wrong.'
            )
        } finally {
            setIsSavingLead(false)
        }
    }

    const chartItems = costResults
        ? [
            { label: 'Model optimization', value: costResults.modelSavings },
            { label: 'Prompt caching', value: costResults.cacheSavings },
            { label: 'Batch processing', value: costResults.batchSavings },
            { label: 'Meterline capacity', value: costResults.capacitySavings },
            { label: 'Request routing', value: costResults.routingSavings },
        ]
        : []

    const maxChartValue = Math.max(
        1,
        ...chartItems.map((item) => Math.max(0, item.value))
    )

    return (
        <section className="workload-section">
            {toastMessage && (
                <div
                    className="success-popup-overlay"
                    role="presentation"
                    onClick={() => setToastMessage('')}
                >
                    <div
                        className={`success-popup ${toastType}`}
                        role="alertdialog"
                        aria-modal="true"
                        onClick={(event) => event.stopPropagation()}
                    >
                        <div className="success-popup-icon">
                            {toastType === 'success' ? '✓' : '!'}
                        </div>

                        <h3>
                            {toastType === 'success'
                                ? 'Successfully Submitted!'
                                : 'Something went wrong'}
                        </h3>

                        <p>{toastMessage}</p>

                        <button type="button" onClick={() => setToastMessage('')}>
                            Okay
                        </button>
                    </div>
                </div>
            )}
            <div className="form-heading">
                <span className="form-tag">WORKLOAD ANALYSIS</span>
                <h2>Analyze your AI workload</h2>
                <p>
                    Tell us about your current AI usage to discover
                    opportunities to reduce costs.
                </p>
            </div>

            <div className="workload-card">
                <h3>Describe Your AI Workload</h3>

                <p>
                    Describe your AI usage in simple English.
                    Meterline will extract the available details.
                </p>

                <textarea
                    value={aiDescription}
                    onChange={(e) => setAiDescription(e.target.value)}
                    placeholder="Example: I use Gemini for 100000 monthly requests, with 1000 input tokens and 500 output tokens per request. I need high quality."
                    rows={4}
                    maxLength={2000}
                />

                <button
                    type="button"
                    onClick={handleAIIntake}
                    disabled={isExtracting}
                >
                    {isExtracting ? 'Extracting...' : 'Extract Workload'}
                </button>

                {intakeMessage && (
                    <p role="status">{intakeMessage}</p>
                )}
            </div>

            <form onSubmit={handleSubmit}>
                {workloads.map((workload, index) => {
                    const providerModels = availableModels.filter(
                        (model) => model.provider === workload.provider
                    )

                    return (
                        <div className="workload-card" key={workload.id}>
                            <div className="workload-card-header">
                                <h3>
                                    Workload {String(index + 1).padStart(2, '0')}
                                </h3>

                                {workloads.length > 1 && (
                                    <button
                                        type="button"
                                        className="remove-workload-button"
                                        onClick={() => removeWorkload(workload.id)}
                                    >
                                        Remove
                                    </button>
                                )}
                            </div>

                            <div className="workload-grid">
                                <div className="form-field">
                                    <label htmlFor={`provider-${workload.id}`}>
                                        Current AI provider {index === 0 && inferredFields.includes('provider') && <em className="inferred-tag">AI inferred</em>}
                                    </label>
                                    <select
                                        id={`provider-${workload.id}`}
                                        value={workload.provider}
                                        onChange={(e) => {
                                            updateWorkload(workload.id, 'provider', e.target.value)
                                            updateWorkload(workload.id, 'model', '')
                                        }}
                                        required
                                    >
                                        <option value="">Select provider</option>
                                        <option value="openai">OpenAI</option>
                                        <option value="anthropic">Anthropic</option>
                                        <option value="google">Google Gemini</option>
                                        <option value="mistral">Mistral</option>
                                        <option value="deepseek">DeepSeek</option>
                                        <option value="groq">Groq</option>
                                        <option value="together">Together AI</option>
                                    </select>
                                </div>

                                <div className="form-field">
                                    <label htmlFor={`model-${workload.id}`}>
                                        Current AI model {index === 0 && inferredFields.includes('model') && <em className="inferred-tag">AI inferred</em>}
                                    </label>

                                    <select
                                        id={`model-${workload.id}`}
                                        value={workload.model}
                                        onChange={(e) =>
                                            updateWorkload(workload.id, 'model', e.target.value)
                                        }
                                        required
                                        disabled={!workload.provider}
                                    >
                                        <option value="">Select model</option>

                                        {workload.model &&
                                            !providerModels.some(model => model.id === workload.model) && (
                                                <option value={workload.model}>
                                                    {workload.model} (AI inferred)
                                                </option>
                                            )}

                                        {providerModels.map((model) => (
                                            <option key={model.id} value={model.id}>
                                                {model.name}
                                            </option>
                                        ))}
                                    </select>

                                    {workload.provider && providerModels.length === 0 && (
                                        <small>No models available for this provider.</small>
                                    )}

                                    {workload.provider && providerModels.length === 0 && (
                                        <small>No models available for this provider.</small>
                                    )}
                                </div>

                                <div className="form-field">
                                    <label htmlFor={`requests-${workload.id}`}>
                                        Monthly API requests {index === 0 && inferredFields.includes('requests') && <em className="inferred-tag">AI inferred</em>}
                                    </label>
                                    <input
                                        type="number"
                                        id={`requests-${workload.id}`}
                                        value={workload.requests}
                                        onChange={(e) =>
                                            updateWorkload(workload.id, 'requests', e.target.value)
                                        }
                                        placeholder="Example: 100000"
                                        min="1"
                                        step="1"
                                        required
                                    />
                                </div>

                                <div className="form-field">
                                    <label htmlFor={`inputTokens-${workload.id}`}>
                                        Average input tokens per request {index === 0 && inferredFields.includes('inputTokens') && <em className="inferred-tag">AI inferred</em>}
                                    </label>
                                    <input
                                        type="number"
                                        id={`inputTokens-${workload.id}`}
                                        value={workload.inputTokens}
                                        onChange={(e) =>
                                            updateWorkload(workload.id, 'inputTokens', e.target.value)
                                        }
                                        placeholder="Example: 2000"
                                        min="0"
                                        required
                                    />
                                </div>

                                <div className="form-field">
                                    <label htmlFor={`outputTokens-${workload.id}`}>
                                        Average output tokens per request {index === 0 && inferredFields.includes('outputTokens') && <em className="inferred-tag">AI inferred</em>}
                                    </label>
                                    <input
                                        type="number"
                                        id={`outputTokens-${workload.id}`}
                                        value={workload.outputTokens}
                                        onChange={(e) =>
                                            updateWorkload(workload.id, 'outputTokens', e.target.value)
                                        }
                                        placeholder="Example: 500"
                                        min="0"
                                        required
                                    />
                                </div>

                                <div className="form-field">
                                    <label htmlFor={`taskType-${workload.id}`}>
                                        Task type {index === 0 && inferredFields.includes('taskType') && <em className="inferred-tag">AI inferred</em>}
                                    </label>
                                    <select
                                        id={`taskType-${workload.id}`}
                                        value={workload.taskType}
                                        onChange={(e) =>
                                            updateWorkload(workload.id, 'taskType', e.target.value)
                                        }
                                        required
                                    >
                                        <option value="">Select task type</option>
                                        <option value="chat">Chat and conversations</option>
                                        <option value="classification">Classification and extraction</option>
                                        <option value="summarization">Summarisation</option>
                                        <option value="code">Code generation</option>
                                        <option value="rag">RAG and question answering</option>
                                        <option value="agentic">Agentic and multi-step tasks</option>
                                    </select>
                                </div>

                                <div className="form-field">
                                    <label htmlFor={`quality-${workload.id}`}>
                                        Quality requirement {index === 0 && inferredFields.includes('quality') && <em className="inferred-tag">AI inferred</em>}
                                    </label>
                                    <select
                                        id={`quality-${workload.id}`}
                                        value={workload.quality}
                                        onChange={(e) =>
                                            updateWorkload(workload.id, 'quality', e.target.value)
                                        }
                                        required
                                    >
                                        <option value="">Select quality requirement</option>
                                        <option value="frontier">Must stay frontier quality</option>
                                        <option value="balanced">Good quality is enough</option>
                                        <option value="economy">Cheapest model that works</option>
                                    </select>
                                </div>

                                <div className="form-field">
                                    <label htmlFor={`repeatedInput-${workload.id}`}>
                                        Repeated input percentage (%) {index === 0 && inferredFields.includes('repeatedInput') && <em className="inferred-tag">AI inferred</em>}
                                    </label>
                                    <input
                                        type="number"
                                        id={`repeatedInput-${workload.id}`}
                                        value={workload.repeatedInput}
                                        onChange={(e) =>
                                            updateWorkload(workload.id, 'repeatedInput', e.target.value)
                                        }
                                        placeholder="Example: 40"
                                        min="0"
                                        max="100"
                                        required
                                    />
                                </div>
                                <div className="form-field">
                                    <label htmlFor={`batchEligiblePercentage-${workload.id}`}>
                                        Batch-eligible traffic (%)
                                    </label>
                                    <input
                                        type="number"
                                        id={`batchEligiblePercentage-${workload.id}`}
                                        value={workload.batchEligiblePercentage ?? '0'}
                                        onChange={(e) =>
                                            updateWorkload(
                                                workload.id,
                                                'batchEligiblePercentage',
                                                e.target.value
                                            )
                                        }
                                        placeholder="Example: 40"
                                        min="0"
                                        max="100"
                                        required
                                    />
                                    <small>
                                        Percentage of requests that can be processed in batches.
                                        Enter 0 if none are eligible.
                                    </small>
                                </div>
                            </div>
                        </div>
                    )
                })}

                {modelError && <p role="status">{modelError}</p>}

                <div className="workload-actions">
                    <button
                        type="button"
                        className="add-workload-button"
                        onClick={addWorkload}
                    >
                        + Add another workload
                    </button>

                    <button
                        type="submit"
                        className="add-workload-button"
                        disabled={isSubmitting}
                    >
                        {isSubmitting ? 'Analyzing...' : 'Analyze workloads'}
                    </button>
                </div>
            </form>

            {submitMessage && <p role="status">{submitMessage}</p>}

            {costResults && (
                <div className="cost-result">
                    <h3>Your AI Cost Optimization Results</h3>

                    <div className="cost-summary-grid">
                        <div>
                            <span>Current Monthly Cost</span>
                            <h2>${costResults.current.toFixed(2)}</h2>
                        </div>
                        <div>
                            <span>Optimized Monthly Cost</span>
                            <h2>${costResults.optimized.toFixed(2)}</h2>
                        </div>
                        <div>
                            <span>Monthly Savings</span>
                            <h2>${costResults.monthlySavings.toFixed(2)}</h2>
                        </div>
                        <div>
                            <span>Annual Savings</span>
                            <h2>${costResults.annualSavings.toFixed(2)}</h2>
                        </div>
                    </div>

                    {costResults.monthlySavings > 1000 && (
                        <div className="recommendation-section">
                            <h3>Unlock more from your AI budget</h3>
                            <p>
                                This workload shows more than $1,000 in estimated monthly savings.
                                Meterline can help eligible teams explore committed-capacity options.
                            </p>
                            <a href="#lead-capture">Talk to Meterline about capacity</a>
                        </div>
                    )}

                    {costResults.monthlySavings < 50 && (
                        <div className="recommendation-section">
                            <h3>Limited Savings Available</h3>
                            <p>
                                Your estimated savings are below $50 per month.
                                This stack may already be efficient. We will not invent extra savings.
                                Sign up below and choose “Tell me when prices drop” to register interest in future updates.
                            </p>
                            <a href="#lead-capture">Tell me when prices drop</a>
                        </div>
                    )}

                    <div className="recommendation-section">
                        <h3>Per-workload breakdown</h3>
                        {costResults.lineResults.map((line) => (
                            <div className="recommendation-card" key={line.id}>
                                <h4>{line.taskType} · {line.model}</h4>
                                <p><strong>Current:</strong> ${line.currentCost.toFixed(2)} / month</p>
                                <p><strong>Suggested:</strong> {line.recommendation} · ${line.optimizedCost.toFixed(2)} / month</p>
                                <p><strong>Estimated savings:</strong> ${line.savings.toFixed(2)} / month</p>
                                <p>{line.reason}</p>
                            </div>
                        ))}
                    </div>

                    <div className="recommendation-section">
                        <h3>Savings Breakdown</h3>

                        {chartItems.map((item) => (
                            <div key={item.label} style={{ marginBottom: '18px' }}>
                                <div style={{
                                    display: 'flex',
                                    justifyContent: 'space-between',
                                    marginBottom: '6px',
                                }}>
                                    <span>{item.label}</span>
                                    <strong>${item.value.toFixed(2)}</strong>
                                </div>
                                <div style={{
                                    height: '12px',
                                    background: '#e5e7eb',
                                    borderRadius: '20px',
                                    overflow: 'hidden',
                                }}>
                                    <div style={{
                                        width: `${Math.max(0, item.value) / maxChartValue * 100}%`,
                                        height: '100%',
                                        background: '#2563eb',
                                        borderRadius: '20px',
                                    }} />
                                </div>
                            </div>
                        ))}
                    </div>

                    <div className="recommendation-section">
                        <h3>Top Model Recommendations</h3>

                        {costResults.recommendedModels.map((model, index) => (
                            <div
                                className="recommendation-card"
                                key={`${model.name}-${index}`}
                            >
                                <h4>{index + 1}. {model.name}</h4>

                                <p>
                                    <strong>Provider:</strong> {model.provider}
                                </p>

                                <p>
                                    <strong>Quality tier:</strong> {model.tier}
                                </p>

                                <p>
                                    <strong>Estimated monthly cost:</strong>{' '}
                                    ${model.monthlyCost.toFixed(2)}
                                </p>

                                {model.reason && <p>{model.reason}</p>}
                            </div>
                        ))}
                    </div>

                    <div className="recommendation-section">
                        <h3>Optimization Explanation</h3>
                        {costResults.reasons.map((reason, index) => (
                            <p key={index}>{reason}</p>
                        ))}
                    </div>
                </div>
            )}

            {shareUrl && (
                <div className="cost-result">
                    <h3>Your Shareable Report</h3>
                    <p>Your report has been saved.</p>

                    <a href={shareUrl} target="_blank" rel="noreferrer">
                        Open your report
                    </a>

                    <button
                        type="button"
                        className="copy-link-button"
                        onClick={handleCopyLink}
                    >
                        Copy Report Link
                    </button>
                </div>
            )}

            {reportId && (
                <div className="cost-result" id="lead-capture">
                    <h3>{costResults && costResults.monthlySavings < 50 ? 'Tell me when prices drop' : 'Get your optimization report'}</h3>
                    <p>Enter your details to register your interest.</p>

                    <form onSubmit={handleLeadSubmit}>
                        <div className="form-field">
                            <label htmlFor="lead-email">Email address *</label>
                            <input
                                id="lead-email"
                                type="email"
                                value={leadEmail}
                                onChange={(e) => setLeadEmail(e.target.value)}
                                placeholder="you@example.com"
                                required
                                maxLength={254}
                            />
                            <small className="field-hint">
                                Enter a valid email address, for example name@gmail.com.
                            </small>
                        </div>

                        <div className="form-field">
                            <label htmlFor="lead-company">Company (optional)</label>
                            <input
                                id="lead-company"
                                type="text"
                                value={leadCompany}
                                onChange={(e) => setLeadCompany(e.target.value)}
                                placeholder="Company name"
                                minLength={2}
                                maxLength={100}
                            />
                            <small className="field-hint">
                                If provided, enter at least 2 characters.
                            </small>
                        </div>

                        <div className="form-field">
                            <label htmlFor="lead-role">Role (optional)</label>
                            <input
                                id="lead-role"
                                type="text"
                                value={leadRole}
                                onChange={(e) => setLeadRole(e.target.value)}
                                placeholder="Your role"
                                minLength={2}
                                maxLength={100}
                            />
                            <small className="field-hint">
                                If provided, enter at least 2 characters.
                            </small>
                        </div>

                        <div className="form-field">
                            <label htmlFor="lead-spend">Monthly AI spend (optional)</label>
                            <select
                                id="lead-spend"
                                value={leadSpend}
                                onChange={(e) => setLeadSpend(e.target.value)}
                            >
                                <option value="">Select spend range</option>
                                <option value="under-100">$0–$100</option>
                                <option value="100-1000">$100–$1,000</option>
                                <option value="1000-5000">$1,000–$5,000</option>
                                <option value="5000-10000">$5,000–$10,000</option>
                                <option value="above-10000">Above $10,000</option>
                            </select>
                        </div>

                        <button type="submit" disabled={isSavingLead}>
                            {isSavingLead ? 'Saving...' : costResults && costResults.monthlySavings < 50 ? 'Tell me when prices drop' : 'Submit Details'}
                        </button>

                        {leadMessage && (
                            <p className="lead-success-message" role="status">
                                <span>✓</span> {leadMessage}
                            </p>
                        )}
                    </form>
                </div>
            )}
        </section>
    )
}

export default WorkloadForm
