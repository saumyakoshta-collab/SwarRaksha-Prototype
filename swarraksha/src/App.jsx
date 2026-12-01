import { useEffect, useRef, useState } from 'react'
import './App.css'
import VoiceCore from './VoiceCoreTemp.jsx'

const API_BASE_URL = 'http://127.0.0.1:8000'

function App() {
  const [currentPage, setCurrentPage] = useState('dashboard')
  const [calls, setCalls] = useState([])
  const [activeCall, setActiveCall] = useState(null)
  const [lastResult, setLastResult] = useState(null)
  const [systemStatus, setSystemStatus] = useState('Ready')
  const [loadingHistory, setLoadingHistory] = useState(false)

  const loadCalls = async () => {
    try {
      setLoadingHistory(true)

      const response = await fetch(`${API_BASE_URL}/api/calls/`)

      if (!response.ok) {
        throw new Error(`Failed to load call history: ${response.status}`)
      }

      const data = await response.json()
      setCalls(Array.isArray(data) ? data : [])
    } catch (error) {
      console.error(error)
    } finally {
      setLoadingHistory(false)
    }
  }

  useEffect(() => {
    loadCalls()
  }, [])

  const handleCallCompleted = (result) => {
    if (!result) return

    setLastResult(result)

    setCalls((previous) => {
      const exists = previous.some(
        (call) => call.call_id === result.call_id
      )

      return exists
        ? previous.map((call) =>
            call.call_id === result.call_id ? result : call
          )
        : [result, ...previous]
    })

    setCurrentPage('result')
  }

  const highRiskCalls = calls.filter(
    (call) =>
      String(
        call?.analysis?.risk_level ||
        call?.risk_level ||
        ''
      ).toUpperCase() === 'HIGH'
  )

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <h1>SwarRaksha</h1>
          <p>Live Call Security</p>
        </div>

        <nav className="navigation">
          {[
            ['dashboard', 'Dashboard'],
            ['analyze', 'Analyze Call'],
            ['history', 'Call History'],
            ['evidence', 'Saved Evidence'],
            ['stats', 'Model Stats'],
          ].map(([page, label]) => (
            <button
              key={page}
              className={
                currentPage === page
                  ? 'nav-item active'
                  : 'nav-item'
              }
              onClick={() => {
                if (page === 'history') {
                  loadCalls()
                }

                setCurrentPage(page)
              }}
            >
              {label}
            </button>
          ))}
        </nav>

        <div className="sidebar-status">
          <strong>System Status</strong>
          <span>{systemStatus}</span>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <h2>
            {currentPage === 'dashboard' && 'Dashboard'}
            {currentPage === 'analyze' && 'Analyze Call'}
            {currentPage === 'result' && 'Call Result'}
            {currentPage === 'history' && 'Call History'}
            {currentPage === 'evidence' && 'Saved Evidence'}
            {currentPage === 'stats' && 'Model Stats'}
          </h2>

          <div className="system-indicator">
            <span className="status-dot"></span>
            {systemStatus}
          </div>
        </header>

        <div className="page-content">
          {currentPage === 'dashboard' && (
            <Dashboard
              calls={calls}
              highRiskCalls={highRiskCalls}
              setCurrentPage={setCurrentPage}
            />
          )}

          {currentPage === 'analyze' && (
            <AnalyzeCall
              activeCall={activeCall}
              setActiveCall={setActiveCall}
              setSystemStatus={setSystemStatus}
              onCallCompleted={handleCallCompleted}
            />
          )}

          {currentPage === 'result' && (
            <ResultView
              result={lastResult}
              setCurrentPage={setCurrentPage}
              setSystemStatus={setSystemStatus}
            />
          )}

          {currentPage === 'history' && (
            <CallHistory
              calls={calls}
              loading={loadingHistory}
            />
          )}

          {currentPage === 'evidence' && <SavedEvidence />}
          {currentPage === 'stats' && <ModelStats />}
        </div>
      </main>
    </div>
  )
}

function Dashboard({
  calls,
  highRiskCalls,
  setCurrentPage,
}) {
  return (
    <section className="dashboard">
      <div className="dashboard-hero">
        <div className="hero-copy">
          <span className="eyebrow">
            LIVE CALL SECURITY
          </span>

          <h1>
            Voice intelligence,
            <br />
            running in real time.
          </h1>

          <p>
            Analyze active calls for voice manipulation
            and conversation risk.
          </p>

          <button
            className="primary-button hero-button"
            onClick={() => setCurrentPage('analyze')}
          >
            Start Live Call
          </button>
        </div>

        <div className="hero-core">
          <VoiceCore />

          <div className="core-label">
            <span className="core-status">
              ● SYSTEM READY
            </span>

            <span className="core-description">
              No active call analysis
            </span>
          </div>
        </div>
      </div>

      <div className="dashboard-stats">
        <div className="minimal-stat">
          <span>Calls Analyzed</span>
          <strong>{calls.length}</strong>
          <small>Live Backend Data</small>
        </div>

        <div className="minimal-stat">
          <span>High Risk Calls</span>
          <strong>{highRiskCalls.length}</strong>
          <small>Backend Analysis</small>
        </div>

        <div className="minimal-stat">
          <span>Frauds Prevented</span>
          <strong>—</strong>
          <small>No measured data yet</small>
        </div>
      </div>

      <div className="dashboard-bottom">
        <div>
          <span className="eyebrow">
            RECENT ACTIVITY
          </span>

          <h2>
            {calls.length === 0
              ? 'No calls analyzed yet.'
              : 'Recent calls'}
          </h2>

          <p>
            Completed live call sessions from the backend
            appear here automatically.
          </p>
        </div>

        {calls.length > 0 && (
          <button
            className="secondary-button"
            onClick={() => setCurrentPage('history')}
          >
            View Call History
          </button>
        )}
      </div>
    </section>
  )
}

function AnalyzeCall({
  activeCall,
  setActiveCall,
  setSystemStatus,
  onCallCompleted,
}) {
  const TARGET_SAMPLE_RATE = 16000
  const ANALYSIS_CHUNK_SECONDS = 3

  const [callState, setCallState] = useState('idle')
  const [callDuration, setCallDuration] = useState(0)
  const [micStatus, setMicStatus] = useState('Available')
  const [micLevel, setMicLevel] = useState(0)
  const [errorMessage, setErrorMessage] = useState('')
  const [analysis, setAnalysis] = useState(null)

  const [challenge, setChallenge] = useState(null)
  const [challengeResult, setChallengeResult] =
    useState(null)

  const [challengeError, setChallengeError] =
    useState('')

  const [challengeBusy, setChallengeBusy] =
    useState(false)

  const mediaStreamRef = useRef(null)
  const audioContextRef = useRef(null)
  const analyserRef = useRef(null)
  const animationFrameRef = useRef(null)
  const processorRef = useRef(null)
  const muteGainRef = useRef(null)

  const audioChunksRef = useRef([])
  const bufferedSamplesRef = useRef(0)

  const activeCallRef = useRef(null)
  const analyzingRef = useRef(false)
  const latestAnalysisRef = useRef(null)

  const speechRecognitionRef = useRef(null)
  const transcriptRef = useRef('')
  const challengeTranscriptRef = useRef('')
  const challengeTriggeredRef = useRef(false)

  const updateMicrophoneLevel = () => {
    if (!analyserRef.current) return

    const analyser = analyserRef.current
    const data = new Uint8Array(analyser.fftSize)

    analyser.getByteTimeDomainData(data)

    let sum = 0

    for (let i = 0; i < data.length; i++) {
      const normalized =
        (data[i] - 128) / 128

      sum += normalized * normalized
    }

    const rms = Math.sqrt(sum / data.length)

    setMicLevel(
      Math.min(
        100,
        Math.round(rms * 200)
      )
    )

    animationFrameRef.current =
      requestAnimationFrame(updateMicrophoneLevel)
  }

  const resampleAudio = (
    input,
    inputSampleRate,
    outputSampleRate
  ) => {
    if (inputSampleRate === outputSampleRate) {
      return input
    }

    const ratio =
      inputSampleRate / outputSampleRate

    const outputLength =
      Math.floor(input.length / ratio)

    const output =
      new Float32Array(outputLength)

    for (let i = 0; i < outputLength; i++) {
      const position = i * ratio
      const index = Math.floor(position)

      const nextIndex =
        Math.min(
          index + 1,
          input.length - 1
        )

      const fraction =
        position - index

      output[i] =
        input[index] * (1 - fraction) +
        input[nextIndex] * fraction
    }

    return output
  }

  const combineChunks = (chunks) => {
    const totalLength = chunks.reduce(
      (total, chunk) =>
        total + chunk.length,
      0
    )

    const combined =
      new Float32Array(totalLength)

    let offset = 0

    for (const chunk of chunks) {
      combined.set(chunk, offset)
      offset += chunk.length
    }

    return combined
  }

  const startSpeechRecognition = () => {
    const SpeechRecognition =
      window.SpeechRecognition ||
      window.webkitSpeechRecognition

    if (!SpeechRecognition) return

    try {
      const recognition =
        new SpeechRecognition()

      recognition.continuous = true
      recognition.interimResults = true
      recognition.lang = 'en-IN'

      recognition.onresult = (event) => {
        let fullTranscript = ''

        for (
          let i = 0;
          i < event.results.length;
          i++
        ) {
          fullTranscript +=
            `${event.results[i][0].transcript} `
        }

        transcriptRef.current =
          fullTranscript.trim()
      }

      recognition.onerror = (event) => {
        console.warn(
          'Speech recognition:',
          event.error
        )
      }

      recognition.onend = () => {
        if (activeCallRef.current) {
          try {
            recognition.start()
          } catch {
            // Already running.
          }
        }
      }

      recognition.start()

      speechRecognitionRef.current =
        recognition
    } catch (error) {
      console.warn(
        'Speech recognition unavailable:',
        error
      )
    }
  }

  const stopSpeechRecognition = () => {
    if (!speechRecognitionRef.current) {
      return
    }

    try {
      speechRecognitionRef.current.stop()
    } catch {
      // Already stopped.
    }

    speechRecognitionRef.current = null
  }

  /*
   * --------------------------------------------------
   * ANALYZE AUDIO
   * --------------------------------------------------
   */

  const analyzeAudioChunk = async (
    audioSamples,
    originalSampleRate
  ) => {
    const currentCall =
      activeCallRef.current

    if (
      !currentCall?.call_id ||
      audioSamples.length === 0
    ) {
      return null
    }

    if (analyzingRef.current) {
      return null
    }

    try {
      analyzingRef.current = true

      setSystemStatus(
        'Analyzing Live Audio'
      )

      const audio16k =
        resampleAudio(
          audioSamples,
          originalSampleRate,
          TARGET_SAMPLE_RATE
        )

      const query =
        new URLSearchParams({
          sample_rate:
            String(TARGET_SAMPLE_RATE),

          transcript:
            transcriptRef.current || '',
        })

      const response =
        await fetch(
          `${API_BASE_URL}/api/calls/${currentCall.call_id}/analyze?${query.toString()}`,
          {
            method: 'POST',

            headers: {
              'Content-Type':
                'application/json',

              Accept:
                'application/json',
            },

            body: JSON.stringify(
              Array.from(audio16k)
            ),
          }
        )

      if (!response.ok) {
        const text =
          await response.text()

        throw new Error(
          `Analysis failed (${response.status}): ${text}`
        )
      }

      const data =
        await response.json()

      if (data.analysis) {
        latestAnalysisRef.current =
          data.analysis

        setAnalysis(
          data.analysis
        )
      }

      /*
       * IMPORTANT:
       *
       * If backend already created a challenge,
       * immediately display it.
       */
      if (data.challenge) {
        setChallenge(
          data.challenge
        )

        challengeTriggeredRef.current =
          true
      }

      setSystemStatus(
        'Call Analysis Active'
      )

      return data
    } catch (error) {
      console.error(
        'Live analysis failed:',
        error
      )

      setErrorMessage(
        error.message ||
          'Live audio analysis failed.'
      )

      setSystemStatus(
        'Analysis Error'
      )

      return null
    } finally {
      analyzingRef.current = false
    }
  }

  /*
   * --------------------------------------------------
   * EVALUATE CHALLENGE
   * --------------------------------------------------
   */

  const evaluateChallenge = async () => {
    const currentCall =
      activeCallRef.current

    const responseRisk =
      Number(
        latestAnalysisRef.current
          ?.final_risk_score
      )

    if (
      !currentCall?.call_id ||
      Number.isNaN(responseRisk)
    ) {
      setChallengeError(
        'The challenge response needs a fresh audio analysis first.'
      )

      return
    }

    setChallengeBusy(true)
    setChallengeError('')

    setSystemStatus(
      'Evaluating Challenge'
    )

    try {
      const query =
        new URLSearchParams({
          response_risk_score:
            String(responseRisk),
        })

      const response =
        await fetch(
          `${API_BASE_URL}/api/calls/${currentCall.call_id}/challenge/evaluate?${query.toString()}`,
          {
            method: 'POST',

            headers: {
              Accept:
                'application/json',
            },
          }
        )

      if (!response.ok) {
        const text =
          await response.text()

        throw new Error(
          `Challenge evaluation failed (${response.status}): ${text}`
        )
      }

      const data =
        await response.json()

      setChallenge(
        data.challenge || null
      )

      setChallengeResult(
        data.challenge?.result || null
      )

      setSystemStatus(
        'Challenge Evaluated'
      )
    } catch (error) {
      console.error(
        'Challenge evaluation failed:',
        error
      )

      setChallengeError(
        error.message ||
          'Unable to evaluate challenge.'
      )

      setSystemStatus(
        'Challenge Error'
      )
    } finally {
      setChallengeBusy(false)
    }
  }

  const processAudioBuffer = (event) => {
    if (
      !activeCallRef.current ||
      !audioContextRef.current
    ) {
      return
    }

    const input =
      event.inputBuffer
        .getChannelData(0)

    const copy =
      new Float32Array(input.length)

    copy.set(input)

    audioChunksRef.current.push(copy)

    bufferedSamplesRef.current +=
      copy.length

    const requiredSamples =
      audioContextRef.current.sampleRate *
      ANALYSIS_CHUNK_SECONDS

    if (
      bufferedSamplesRef.current >=
      requiredSamples
    ) {
      const combined =
        combineChunks(
          audioChunksRef.current
        )

      audioChunksRef.current = []
      bufferedSamplesRef.current = 0

      analyzeAudioChunk(
        combined,
        audioContextRef.current.sampleRate
      )
    }
  }

  /*
   * --------------------------------------------------
   * START CALL
   * --------------------------------------------------
   */

  const startCall = async () => {
    try {
      setErrorMessage('')
      setChallenge(null)
      setChallengeResult(null)
      setChallengeError('')

      challengeTriggeredRef.current =
        false

      if (
        !navigator.mediaDevices?.getUserMedia
      ) {
        throw new Error(
          'Microphone API is unavailable in this browser.'
        )
      }

      const backendResponse =
        await fetch(
          `${API_BASE_URL}/api/calls/start`,
          {
            method: 'POST',

            headers: {
              Accept:
                'application/json',
            },
          }
        )

      if (!backendResponse.ok) {
        throw new Error(
          `Backend start failed: ${backendResponse.status}`
        )
      }

      const backendCall =
        await backendResponse.json()

      const stream =
        await navigator.mediaDevices.getUserMedia(
          {
            audio: {
              channelCount: 1,
              echoCancellation: true,
              noiseSuppression: true,
              autoGainControl: true,
            },
          }
        )

      mediaStreamRef.current =
        stream

      const AudioContext =
        window.AudioContext ||
        window.webkitAudioContext

      if (!AudioContext) {
        throw new Error(
          'Web Audio API is unavailable.'
        )
      }

      const audioContext =
        new AudioContext()

      const source =
        audioContext.createMediaStreamSource(
          stream
        )

      const analyser =
        audioContext.createAnalyser()

      analyser.fftSize = 256

      const processor =
        audioContext.createScriptProcessor(
          4096,
          1,
          1
        )

      const muteGain =
        audioContext.createGain()

      muteGain.gain.value = 0

      source.connect(analyser)
      source.connect(processor)

      processor.connect(
        muteGain
      )

      muteGain.connect(
        audioContext.destination
      )

      processor.onaudioprocess =
        processAudioBuffer

      audioContextRef.current =
        audioContext

      analyserRef.current =
        analyser

      processorRef.current =
        processor

      muteGainRef.current =
        muteGain

      activeCallRef.current =
        backendCall

      setActiveCall(
        backendCall
      )

      audioChunksRef.current = []
      bufferedSamplesRef.current = 0

      latestAnalysisRef.current = null
      transcriptRef.current = ''

      setAnalysis(null)

      setMicStatus('Active')
      setCallDuration(0)
      setCallState('active')

      setSystemStatus(
        'Call Analysis Active'
      )

      startSpeechRecognition()
      updateMicrophoneLevel()
    } catch (error) {
      console.error(
        'Call start failed:',
        error
      )

      stopMicrophone()
      stopSpeechRecognition()

      setMicStatus(
        'Unavailable'
      )

      setSystemStatus('Ready')

      setErrorMessage(
        error.message ||
          'Unable to start call.'
      )
    }
  }

  /*
   * --------------------------------------------------
   * STOP MICROPHONE
   * --------------------------------------------------
   */

  const stopMicrophone = () => {
    activeCallRef.current = null

    if (mediaStreamRef.current) {
      mediaStreamRef.current
        .getTracks()
        .forEach(
          (track) =>
            track.stop()
        )

      mediaStreamRef.current =
        null
    }

    if (animationFrameRef.current) {
      cancelAnimationFrame(
        animationFrameRef.current
      )

      animationFrameRef.current =
        null
    }

    if (processorRef.current) {
      try {
        processorRef.current.disconnect()
      } catch {}

      processorRef.current = null
    }

    if (muteGainRef.current) {
      try {
        muteGainRef.current.disconnect()
      } catch {}

      muteGainRef.current = null
    }

    if (audioContextRef.current) {
      try {
        audioContextRef.current.close()
      } catch {}

      audioContextRef.current =
        null
    }

    analyserRef.current = null

    audioChunksRef.current = []
    bufferedSamplesRef.current = 0

    setMicLevel(0)
    setMicStatus('Available')
  }

  /*
   * --------------------------------------------------
   * END CALL
   * --------------------------------------------------
   */

  const endCall = async () => {
    const currentCall =
      activeCallRef.current

    if (!currentCall?.call_id) {
      setErrorMessage(
        'No active backend call session.'
      )

      return
    }

    try {
      setSystemStatus(
        'Finalizing Analysis...'
      )

      if (
        audioChunksRef.current.length > 0 &&
        audioContextRef.current
      ) {
        const remaining =
          combineChunks(
            audioChunksRef.current
          )

        audioChunksRef.current = []
        bufferedSamplesRef.current = 0

        if (
          remaining.length >=
          audioContextRef.current.sampleRate *
            1.5
        ) {
          await analyzeAudioChunk(
            remaining,
            audioContextRef.current.sampleRate
          )
        }
      }

      stopSpeechRecognition()

      const completedCallId =
        currentCall.call_id

      stopMicrophone()

      const response =
        await fetch(
          `${API_BASE_URL}/api/calls/${completedCallId}/end`,
          {
            method: 'POST',

            headers: {
              Accept:
                'application/json',
            },
          }
        )

      if (!response.ok) {
        throw new Error(
          `Backend end failed: ${response.status}`
        )
      }

      const completedCall =
        await response.json()

      if (
        latestAnalysisRef.current &&
        !completedCall.analysis
      ) {
        completedCall.analysis =
          latestAnalysisRef.current
      }

      setCallState('ended')
      setActiveCall(null)
      setSystemStatus('Ready')

      onCallCompleted(
        completedCall
      )
    } catch (error) {
      console.error(
        'Call end failed:',
        error
      )

      setSystemStatus(
        'Call End Failed'
      )

      setErrorMessage(
        error.message ||
          'Unable to end call.'
      )
    }
  }

  useEffect(() => {
    if (callState !== 'active') {
      return
    }

    const timer =
      setInterval(() => {
        setCallDuration(
          (previous) =>
            previous + 1
        )
      }, 1000)

    return () =>
      clearInterval(timer)
  }, [callState])

  useEffect(() => {
    return () => {
      stopSpeechRecognition()
      stopMicrophone()
    }
  }, [])

  const formatDuration = (
    seconds
  ) => {
    const minutes =
      Math.floor(seconds / 60)

    const remaining =
      seconds % 60

    return `${String(minutes).padStart(
      2,
      '0'
    )}:${String(remaining).padStart(
      2,
      '0'
    )}`
  }

  const riskScore =
    Number(
      analysis?.final_risk_score
    )

  const isHighRisk =
    Number.isFinite(riskScore) &&
    riskScore >= 70

  return (
    <section>
      <div className="page-heading">
        <div>
          <h1>Analyze Call</h1>

          <p>
            Live microphone analysis
            for an active call.
          </p>
        </div>

        <span>
          {callState === 'active'
            ? 'Call Active'
            : 'No Active Call'}
        </span>
      </div>

      {errorMessage && (
        <div className="privacy-note">
          {errorMessage}
        </div>
      )}

      {callState !== 'active' ? (
        <div className="start-call-panel">
          <h2>
            Start Live Call
          </h2>

          <p>
            Start a live microphone
            session and analyze the
            incoming audio.
          </p>

          <div className="info-row">
            <div>
              <strong>
                Microphone
              </strong>

              <span>
                {micStatus}
              </span>
            </div>

            <div>
              <strong>
                Analysis Engine
              </strong>

              <span>
                Backend Connected
              </span>
            </div>
          </div>

          <button
            className="primary-button"
            onClick={startCall}
          >
            Start Live Call
          </button>
        </div>
      ) : (
        <>
          <div className="live-call-header">
            <div>
              <span className="live-indicator">
                ● LIVE CALL
              </span>

              <h2>
                Active Call Analysis
              </h2>

              {activeCall?.call_id && (
                <small>
                  Call ID:{' '}
                  {activeCall.call_id}
                </small>
              )}
            </div>

            <div className="call-duration">
              {formatDuration(
                callDuration
              )}
            </div>
          </div>

          <div className="risk-panel">
            <span>
              Live Risk Score
            </span>

            <strong className="risk-score">
              {analysis
                ? analysis.final_risk_score
                : '—'}

              {analysis && (
                <small>
                  /100
                </small>
              )}
            </strong>

            <span>
              {analysis
                ? analysis.risk_level
                : 'Awaiting Analysis'}
            </span>

            <small>
              {analysis
                ? analysis.confidence
                : 'Analyzing live microphone audio...'}
            </small>
          </div>

          <div className="analysis-grid">
            <div className="analysis-card">
              <div className="card-header">
                <h3>
                  Live Audio Input
                </h3>

                <span>
                  {micStatus}
                </span>
              </div>

              <p>
                Real microphone samples
                are analyzed in 3-second
                windows.
              </p>

              <div className="mic-level">
                <div
                  className="mic-level-fill"
                  style={{
                    width: `${micLevel}%`,
                  }}
                />
              </div>

              <small>
                Input activity:{' '}
                {micLevel}%
              </small>
            </div>

            <div className="analysis-card">
              <div className="card-header">
                <h3>
                  Layer 1: Spectral Analysis
                </h3>

                <span>
                  {analysis
                    ? 'LIVE'
                    : 'Awaiting Backend'}
                </span>
              </div>

              {analysis ? (
                <>
                  <p>
                    Voice authenticity
                    is calculated from
                    acoustic and spectral
                    features.
                  </p>

                  <div className="analysis-value">
                    {
                      analysis.voice_authenticity_score
                    }
                    /100
                  </div>

                  <small>
                    Voice risk:{' '}
                    {
                      analysis.voice_risk_score
                    }
                    /100
                  </small>

                  {analysis.voice_features && (
                    <small>
                      Spectral centroid:{' '}
                      {Number(
                        analysis
                          .voice_features
                          .spectral_centroid
                      ).toFixed(2)}
                    </small>
                  )}
                </>
              ) : (
                <>
                  <p>
                    Waiting for the first
                    analyzed audio window.
                  </p>

                  <div className="analysis-value">
                    —
                  </div>
                </>
              )}
            </div>

            <div className="analysis-card">
              <div className="card-header">
                <h3>
                  Conversation Analysis
                </h3>

                <span>
                  {analysis
                    ? 'LIVE'
                    : 'Awaiting Backend'}
                </span>
              </div>

              {analysis ? (
                <>
                  <p>
                    Speech is checked for
                    scam-related language
                    and signals.
                  </p>

                  <div className="analysis-value">
                    {
                      analysis.conversation_risk_score
                    }
                    /100
                  </div>

                  <small>
                    {analysis
                      .matched_indicators
                      ?.length
                      ? `Indicators: ${analysis.matched_indicators.join(
                          ', '
                        )}`
                      : 'No scam indicators detected'}
                  </small>

                  <small>
                    Speech rate:{' '}
                    {analysis.speech_rate_wpm ??
                      '—'}{' '}
                    WPM
                  </small>
                </>
              ) : (
                <>
                  <p>
                    Speech-to-text and
                    conversation analysis
                    are waiting for live data.
                  </p>

                  <div className="analysis-value">
                    —
                  </div>
                </>
              )}
            </div>

            {/* ========================================
                LAYER 2
               ======================================== */}

            <div className="analysis-card">
              <div className="card-header">
                <h3>
                  Layer 2: Challenge-Response
                </h3>

                <span>
                  {challengeResult
                    ? 'EVALUATED'
                    : challenge
                      ? 'CHALLENGE ACTIVE'
                      : challengeBusy
                        ? 'TRIGGERING...'
                        : analysis
                          ? 'ACTIVATING'
                          : 'WAITING'}
                </span>
              </div>

              {!analysis && (
                <>
                  <p>
                    Challenge-response will
                    activate after the first
                    live analysis.
                  </p>

                  <div className="challenge-flow">
                    Waiting for analysis...
                  </div>
                </>
              )}

              {analysis &&
                !challenge &&
                !challengeResult && (
                  <>
                    <p>
                      Live analysis received.
                      Preparing the challenge-response
                      verification.
                    </p>

                    <div className="challenge-flow">
                      {challengeBusy
                        ? 'Triggering challenge...'
                        : 'Challenge activation in progress...'}
                    </div>
                  </>
                )}

              {challenge &&
                !challengeResult && (
                  <>
                    <p>
                      Ask the caller to repeat
                      the following challenge
                      phrase:
                    </p>

                    <div className="challenge-flow">
                      <strong>
                        {challenge.challenge}
                      </strong>

                      <span>
                        Awaiting response
                      </span>
                    </div>

                    <p>
                      Keep the microphone
                      active while the caller
                      responds, then evaluate
                      the response using the
                      backend challenge endpoint.
                    </p>

                    <button
                      className="secondary-button"
                      onClick={
                        evaluateChallenge
                      }
                      disabled={
                        challengeBusy ||
                        !latestAnalysisRef.current
                      }
                    >
                      {challengeBusy
                        ? 'Evaluating...'
                        : 'Evaluate Response'}
                    </button>

                    {challengeError && (
                      <small>
                        {challengeError}
                      </small>
                    )}
                  </>
                )}

              {challengeResult && (
                <div className="challenge-flow">
                  <strong>
                    Result:{' '}
                    {challengeResult}
                  </strong>

                  <span>
                    {challengeResult ===
                    'PASS'
                      ? 'Challenge passed.'
                      : 'Challenge failed.'}
                  </span>
                </div>
              )}

              {challengeError &&
                !challengeResult && (
                  <small>
                    {challengeError}
                  </small>
                )}
            </div>
          </div>

          <div className="live-analysis-status">
            <strong>
              Live Analysis Status
            </strong>

            <span>
              {analysis
                ? `Risk: ${analysis.final_risk_score}/100 • Trust: ${analysis.final_trust_score}/100`
                : 'Collecting the first 3-second audio window...'}
            </span>
          </div>

          <button
            className="danger-button"
            onClick={endCall}
          >
            Stop / End Call
          </button>
        </>
      )}
    </section>
  )
}

function ResultView({
  result,
  setCurrentPage,
  setSystemStatus,
}) {
  const [saving, setSaving] =
    useState(false)

  const [saveMessage, setSaveMessage] =
    useState('')

  if (!result) {
    return (
      <section>
        <div className="page-heading">
          <div>
            <h1>
              Call Result
            </h1>

            <p>
              Final result from the
              completed live call.
            </p>
          </div>
        </div>

        <div className="empty-state">
          <h2>
            No completed call
          </h2>

          <p>
            A completed backend call
            session will appear here.
          </p>

          <button
            className="primary-button"
            onClick={() =>
              setCurrentPage('analyze')
            }
          >
            Start Live Call
          </button>
        </div>
      </section>
    )
  }

  const analysis =
    result.analysis

  const riskScore =
    Number(
      analysis?.final_risk_score ?? 0
    )

  const isHighRisk =
    riskScore >= 70

  const saveEvidence = async () => {
    if (
      !result.call_id ||
      !isHighRisk
    ) {
      return
    }

    try {
      setSaving(true)
      setSaveMessage('')

      setSystemStatus(
        'Saving Evidence...'
      )

      const response =
        await fetch(
          `${API_BASE_URL}/api/calls/${result.call_id}/evidence`,
          {
            method: 'POST',

            headers: {
              Accept:
                'application/json',
            },
          }
        )

      const data =
        await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail ||
            `Evidence save failed: ${response.status}`
        )
      }

      setSaveMessage(
        'Evidence saved successfully.'
      )

      setSystemStatus(
        'Evidence Saved'
      )
    } catch (error) {
      console.error(error)

      setSaveMessage(
        error.message ||
          'Unable to save evidence.'
      )

      setSystemStatus(
        'Evidence Save Failed'
      )
    } finally {
      setSaving(false)
    }
  }

  return (
    <section>
      <div className="page-heading">
        <div>
          <h1>
            Call Result
          </h1>

          <p>
            Final result from the real
            SwarRaksha backend pipeline.
          </p>
        </div>

        <span>
          {result.status}
        </span>
      </div>

      {analysis ? (
        <>
          <div className="result-score-panel">
            <span>
              Final Risk Score
            </span>

            <strong>
              {analysis.final_risk_score}
              <small>
                /100
              </small>
            </strong>

            <span>
              {analysis.risk_level}
            </span>

            <small>
              Trust Score:{' '}
              {analysis.final_trust_score}
              /100
            </small>
          </div>

          <div className="section">
            <div className="section-header">
              <h2>
                AI Analysis
              </h2>
            </div>

            <div className="analysis-grid">
              <div className="analysis-card">
                <h3>
                  Voice Authenticity
                </h3>

                <div className="analysis-value">
                  {
                    analysis.voice_authenticity_score
                  }
                  /100
                </div>

                <small>
                  Voice Risk:{' '}
                  {
                    analysis.voice_risk_score
                  }
                  /100
                </small>
              </div>

              <div className="analysis-card">
                <h3>
                  Conversation Risk
                </h3>

                <div className="analysis-value">
                  {
                    analysis.conversation_risk_score
                  }
                  /100
                </div>

                <small>
                  {analysis
                    .matched_indicators
                    ?.length
                    ? analysis.matched_indicators.join(
                        ', '
                      )
                    : 'No matched indicators'}
                </small>
              </div>

              <div className="analysis-card">
                <h3>
                  Final Trust
                </h3>

                <div className="analysis-value">
                  {
                    analysis.final_trust_score
                  }
                  /100
                </div>

                <small>
                  Signal difference:{' '}
                  {
                    analysis.signal_difference
                  }
                </small>
              </div>

              <div className="analysis-card">
                <h3>
                  Confidence
                </h3>

                <div className="analysis-value">
                  {analysis.confidence}
                </div>
              </div>

              <div className="analysis-card">
                <h3>
                  Challenge-Response
                </h3>

                <div className="analysis-value">
                  {result.challenge?.result ||
                    result.challenge?.state ||
                    'Not Triggered'}
                </div>
              </div>
            </div>
          </div>

          {isHighRisk && (
            <div className="evidence-panel">
              <h3>
                High Risk Evidence
              </h3>

              <p>
                Save the latest analyzed
                audio segment as encrypted
                evidence.
              </p>

              <button
                className="primary-button"
                onClick={saveEvidence}
                disabled={saving}
              >
                {saving
                  ? 'Saving...'
                  : 'Save as Evidence'}
              </button>

              {saveMessage && (
                <p>
                  {saveMessage}
                </p>
              )}
            </div>
          )}
        </>
      ) : (
        <div className="privacy-note">
          This call has a real backend
          session record, but no analysis
          result was generated before the
          call ended.
        </div>
      )}

      <div className="section">
        <div className="section-header">
          <h2>
            Call Session Details
          </h2>
        </div>

        <div className="analysis-grid">
          <div className="analysis-card">
            <h3>
              Call ID
            </h3>

            <div className="analysis-value">
              {result.call_id}
            </div>
          </div>

          <div className="analysis-card">
            <h3>
              Started At
            </h3>

            <div className="analysis-value">
              {formatDateTime(
                result.started_at
              )}
            </div>
          </div>

          <div className="analysis-card">
            <h3>
              Ended At
            </h3>

            <div className="analysis-value">
              {formatDateTime(
                result.ended_at
              )}
            </div>
          </div>

          <div className="analysis-card">
            <h3>
              Duration
            </h3>

            <div className="analysis-value">
              {formatBackendDuration(
                result.duration_seconds
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="privacy-note">
        All risk values shown here come
        from the actual backend
        audio-analysis pipeline.
      </div>

      <button
        className="secondary-button"
        onClick={() =>
          setCurrentPage('history')
        }
      >
        View Call History
      </button>
    </section>
  )
}

function CallHistory({
  calls,
  loading,
}) {
  return (
    <section>
      <div className="page-heading">
        <div>
          <h1>
            Call History
          </h1>

          <p>
            Real metadata from completed
            backend call sessions.
          </p>
        </div>
      </div>

      <div className="privacy-note">
        Calls are not recorded by default.
        History contains backend session
        metadata.
      </div>

      {loading ? (
        <div className="empty-state">
          <h2>
            Loading call history...
          </h2>
        </div>
      ) : calls.length === 0 ? (
        <div className="empty-state">
          <h2>
            No calls analyzed yet
          </h2>

          <p>
            Completed live call sessions
            will automatically appear here.
          </p>
        </div>
      ) : (
        <CallTable
          calls={calls}
        />
      )}
    </section>
  )
}

function CallTable({ calls }) {
  return (
    <div className="table-container">
      <table>
        <thead>
          <tr>
            <th>
              Call ID
            </th>

            <th>
              Started
            </th>

            <th>
              Ended
            </th>

            <th>
              Duration
            </th>

            <th>
              Status
            </th>

            <th>
              Risk
            </th>
          </tr>
        </thead>

        <tbody>
          {calls.map((call) => {
            const analysis =
              call.analysis

            return (
              <tr
                key={call.call_id}
              >
                <td>
                  <span
                    title={
                      call.call_id
                    }
                  >
                    {shortenId(
                      call.call_id
                    )}
                  </span>
                </td>

                <td>
                  {formatDateTime(
                    call.started_at
                  )}
                </td>

                <td>
                  {formatDateTime(
                    call.ended_at
                  )}
                </td>

                <td>
                  {formatBackendDuration(
                    call.duration_seconds
                  )}
                </td>

                <td>
                  {call.status}
                </td>

                <td>
                  {analysis
                    ?.final_risk_score ??
                    '—'}
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

function SavedEvidence() {
  const [evidence, setEvidence] =
    useState([])

  const [loading, setLoading] =
    useState(true)

  const [errorMessage, setErrorMessage] =
    useState('')

  const loadEvidence = async () => {
    try {
      setLoading(true)
      setErrorMessage('')

      const response =
        await fetch(
          `${API_BASE_URL}/api/calls/evidence/`
        )

      if (!response.ok) {
        throw new Error(
          `Failed to load evidence: ${response.status}`
        )
      }

      const data =
        await response.json()

      setEvidence(
        Array.isArray(data)
          ? data
          : []
      )
    } catch (error) {
      console.error(error)

      setErrorMessage(
        error.message ||
          'Unable to load saved evidence.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadEvidence()
  }, [])

  return (
    <section>
      <div className="page-heading">
        <div>
          <h1>
            Saved Evidence
          </h1>

          <p>
            Encrypted evidence preserved
            from high-risk call analyses.
          </p>
        </div>

        <button
          className="secondary-button"
          onClick={loadEvidence}
        >
          Refresh Evidence
        </button>
      </div>

      <div className="privacy-note">
        Evidence records are loaded
        directly from the SwarRaksha
        backend. Audio is encrypted
        before it is stored.
      </div>

      {errorMessage && (
        <div className="privacy-note">
          {errorMessage}
        </div>
      )}

      {loading ? (
        <div className="empty-state">
          <h2>
            Loading evidence...
          </h2>
        </div>
      ) : evidence.length === 0 ? (
        <div className="empty-state">
          <h2>
            No saved evidence
          </h2>

          <p>
            High-risk evidence explicitly
            saved by the analysis system
            will appear here.
          </p>
        </div>
      ) : (
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>
                  Evidence ID
                </th>

                <th>
                  Timestamp
                </th>

                <th>
                  Risk Score
                </th>

                <th>
                  Risk Level
                </th>

                <th>
                  Security
                </th>

                <th>
                  Encrypted File
                </th>
              </tr>
            </thead>

            <tbody>
              {evidence.map(
                (item) => (
                  <tr
                    key={
                      item.evidence_id
                    }
                  >
                    <td>
                      {
                        item.evidence_id
                      }
                    </td>

                    <td>
                      {formatDateTime(
                        item.timestamp
                      )}
                    </td>

                    <td>
                      {item.risk_score}
                      /100
                    </td>

                    <td>
                      {item.risk_level}
                    </td>

                    <td>
                      {item.encrypted
                        ? 'Encrypted'
                        : 'Not Encrypted'}
                    </td>

                    <td>
                      {item.filename}
                    </td>
                  </tr>
                )
              )}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}

function ModelStats() {
  return (
    <section>
      <div className="page-heading">
        <div>
          <h1>
            Model Stats
          </h1>

          <p>
            Measured model evaluation
            results.
          </p>
        </div>
      </div>

      <div className="privacy-note">
        These metrics will be populated
        from actual model evaluation
        results. No placeholder
        performance numbers are displayed.
      </div>

      <div className="stat-grid">
        <StatCard
          title="Precision"
          value="—"
          label="Awaiting Measured Result"
        />

        <StatCard
          title="Recall"
          value="—"
          label="Awaiting Measured Result"
        />

        <StatCard
          title="Accuracy"
          value="—"
          label="Awaiting Measured Result"
        />
      </div>

      <div className="confusion-matrix">
        <h2>
          Confusion Matrix
        </h2>

        <p>
          Actual measured model evaluation
          will appear here.
        </p>

        <div className="matrix-placeholder">
          <span>
            No evaluation data connected
          </span>
        </div>
      </div>
    </section>
  )
}

function StatCard({
  title,
  value,
  label,
}) {
  return (
    <div className="stat-card">
      <span>
        {title}
      </span>

      <strong>
        {value}
      </strong>

      <small>
        {label}
      </small>
    </div>
  )
}

function shortenId(id) {
  if (!id) return '—'

  if (id.length <= 12) {
    return id
  }

  return `${id.slice(0, 8)}...`
}

function formatDateTime(value) {
  if (!value) return '—'

  const date =
    new Date(value)

  if (
    Number.isNaN(
      date.getTime()
    )
  ) {
    return value
  }

  return date.toLocaleString()
}

function formatBackendDuration(
  seconds
) {
  if (
    seconds === null ||
    seconds === undefined
  ) {
    return '—'
  }

  const numericSeconds =
    Number(seconds)

  if (
    Number.isNaN(
      numericSeconds
    )
  ) {
    return '—'
  }

  const minutes =
    Math.floor(
      numericSeconds / 60
    )

  const remainingSeconds =
    numericSeconds % 60

  return `${String(minutes).padStart(
    2,
    '0'
  )}:${String(
    remainingSeconds
  ).padStart(2, '0')}`
}

export default App