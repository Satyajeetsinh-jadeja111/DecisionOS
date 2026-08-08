export default function HomePage(): JSX.Element {
  // M0.1 blank application shell (unauthenticated). The authenticated dashboard
  // lands in M0.2 with the auth flow.
  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-3 p-8 text-center">
      <h1 className="text-3xl font-semibold tracking-tight">DecisionOS</h1>
      <p className="max-w-md text-neutral-500 dark:text-neutral-400">
        The AI Operating System for Every Important Decision.
      </p>
      <p className="text-sm text-neutral-400 dark:text-neutral-500">
        Application shell — foundation ready (M0.1).
      </p>
    </main>
  );
}
