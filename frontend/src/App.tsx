import heroImg from './assets/hero.png'

const pipelineStages = [
  {
    step: '01',
    title: 'Shape the hook',
    body: 'Capture a premise, tone, and audience target before generation starts.',
  },
  {
    step: '02',
    title: 'Build the story spine',
    body: 'Turn raw ideas into a scene-by-scene outline with pacing that holds attention.',
  },
  {
    step: '03',
    title: 'Generate the package',
    body: 'Produce narration, visual direction, and assembly notes as one coordinated batch.',
  },
]

const signals = [
  { label: 'Script drafts', value: '12' },
  { label: 'Scene beats', value: '48' },
  { label: 'Delivery modes', value: '3' },
]

const cards = [
  {
    title: 'Narrative control',
    text: 'Keep the story aligned from prompt to final cut with a single creative source of truth.',
  },
  {
    title: 'Visual planning',
    text: 'Track image rhythm, shot intent, and composition cues alongside the script.',
  },
  {
    title: 'Assembly ready',
    text: 'Package outputs so downstream tools can render, edit, and publish without rework.',
  },
]

function App() {
  return (
    <main className="min-h-screen overflow-hidden bg-[#050816] text-slate-100">
      <div className="absolute inset-0 -z-10 bg-[radial-gradient(circle_at_top,_rgba(124,58,237,0.28),_transparent_40%),radial-gradient(circle_at_80%_20%,_rgba(14,165,233,0.18),_transparent_28%),linear-gradient(180deg,_#0b1022_0%,_#050816_55%,_#04050d_100%)]" />
      <div className="absolute inset-x-0 top-0 -z-10 h-[38rem] bg-[linear-gradient(to_right,transparent,rgba(255,255,255,0.04),transparent)] [mask-image:linear-gradient(to_bottom,black,transparent)]" />

      <div className="mx-auto flex min-h-screen max-w-7xl flex-col px-6 py-6 sm:px-8 lg:px-10">
        <header className="flex items-center justify-between border-b border-white/10 pb-5">
          <div>
            <p className="text-xs uppercase tracking-[0.4em] text-cyan-300/80">
              ChronicleAI
            </p>
            <p className="mt-2 text-sm text-slate-400">
              AI showrunner pipeline for short-form stories
            </p>
          </div>
          <div className="rounded-full border border-white/10 bg-white/5 px-4 py-2 text-xs font-medium uppercase tracking-[0.28em] text-slate-200 backdrop-blur">
            Vite + Tailwind
          </div>
        </header>

        <section className="grid flex-1 items-center gap-10 py-12 lg:grid-cols-[1.15fr_0.85fr] lg:py-16">
          <div className="max-w-2xl">
            <div className="inline-flex items-center gap-2 rounded-full border border-cyan-400/20 bg-cyan-400/10 px-4 py-2 text-sm text-cyan-200">
              <span className="h-2 w-2 rounded-full bg-cyan-300 shadow-[0_0_18px_rgba(103,232,249,0.9)]" />
              From prompt to release-ready narrative package
            </div>

            <h1 className="mt-6 max-w-xl text-5xl font-semibold tracking-tight text-white sm:text-6xl lg:text-7xl">
              Turn research into a cinematic story engine.
            </h1>

            <p className="mt-6 max-w-xl text-lg leading-8 text-slate-300 sm:text-xl">
              ChronicleAI coordinates outlining, scene planning, generation, and assembly so a
              simple idea can become a structured short-drama workflow.
            </p>

            <div className="mt-8 flex flex-wrap gap-3">
              <a
                href="#pipeline"
                className="rounded-full bg-white px-5 py-3 text-sm font-semibold text-slate-950 transition hover:-translate-y-0.5 hover:bg-cyan-100"
              >
                Explore pipeline
              </a>
              <a
                href="#outputs"
                className="rounded-full border border-white/15 bg-white/5 px-5 py-3 text-sm font-semibold text-white transition hover:-translate-y-0.5 hover:bg-white/10"
              >
                Review outputs
              </a>
            </div>

            <div className="mt-10 grid gap-4 sm:grid-cols-3">
              {signals.map((signal) => (
                <div
                  key={signal.label}
                  className="rounded-2xl border border-white/10 bg-white/5 p-4 backdrop-blur"
                >
                  <p className="text-3xl font-semibold text-white">{signal.value}</p>
                  <p className="mt-2 text-sm text-slate-400">{signal.label}</p>
                </div>
              ))}
            </div>
          </div>

          <div className="relative">
            <div className="absolute -left-6 top-8 h-40 w-40 rounded-full bg-fuchsia-500/20 blur-3xl" />
            <div className="absolute -right-2 bottom-6 h-40 w-40 rounded-full bg-cyan-400/15 blur-3xl" />

            <div className="relative rounded-[2rem] border border-white/10 bg-slate-950/70 p-4 shadow-2xl shadow-cyan-950/30 backdrop-blur-xl">
              <div className="flex items-center justify-between border-b border-white/10 px-2 pb-4">
                <div>
                  <p className="text-xs uppercase tracking-[0.35em] text-slate-500">Live board</p>
                  <p className="mt-1 text-lg font-medium text-white">Episode assembly</p>
                </div>
                <span className="rounded-full border border-emerald-400/20 bg-emerald-400/10 px-3 py-1 text-xs text-emerald-200">
                  Ready
                </span>
              </div>

              <div className="mt-4 grid gap-4">
                <div className="rounded-3xl border border-white/10 bg-[linear-gradient(180deg,rgba(255,255,255,0.05),rgba(255,255,255,0.02))] p-4">
                  <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Current brief</p>
                  <p className="mt-3 text-2xl font-semibold text-white">
                    Historical drama, 90 seconds, emotionally sharp.
                  </p>
                  <p className="mt-3 max-w-sm text-sm leading-6 text-slate-300">
                    A compact story frame with a clear hook, a clean arc, and visuals that can be
                    handed off to generation tools.
                  </p>
                </div>

                <div className="overflow-hidden rounded-3xl border border-white/10 bg-white/5">
                  <img
                    src={heroImg}
                    alt="Abstract ChronicleAI layering graphic"
                    className="h-72 w-full object-cover"
                  />
                </div>
              </div>
            </div>
          </div>
        </section>

        <section id="pipeline" className="grid gap-4 border-t border-white/10 py-10 lg:grid-cols-3">
          {pipelineStages.map((stage) => (
            <article
              key={stage.step}
              className="rounded-3xl border border-white/10 bg-white/5 p-6 backdrop-blur"
            >
              <p className="text-sm font-medium tracking-[0.35em] text-cyan-300">{stage.step}</p>
              <h2 className="mt-4 text-2xl font-semibold text-white">{stage.title}</h2>
              <p className="mt-3 text-sm leading-7 text-slate-300">{stage.body}</p>
            </article>
          ))}
        </section>

        <section id="outputs" className="grid gap-4 pb-10 lg:grid-cols-3">
          {cards.map((card) => (
            <article
              key={card.title}
              className="rounded-[1.75rem] border border-white/10 bg-slate-950/50 p-6"
            >
              <h2 className="text-xl font-semibold text-white">{card.title}</h2>
              <p className="mt-3 text-sm leading-7 text-slate-300">{card.text}</p>
            </article>
          ))}
        </section>
      </div>
    </main>
  )
}

export default App
