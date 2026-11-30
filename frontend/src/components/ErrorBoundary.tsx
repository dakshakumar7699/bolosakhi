import { Component, type ErrorInfo, type ReactNode } from "react";

interface Props {
  children: ReactNode;
  /** Short message shown in place of the failed section (already in the user's language). */
  message: string;
  retryLabel: string;
  /** Changing this (e.g. the language) clears the error and retries rendering. */
  resetKey?: string;
  /** Whole-page fallback: offers a full reload instead of re-rendering the section. */
  fullPage?: boolean;
}

interface State {
  error: Error | null;
}

/** Catches render errors in one part of the UI so the rest of BoloSakhi stays usable.
 *  It does not hide the error: it is logged to the console with its component stack. */
export class ErrorBoundary extends Component<Props, State> {
  state: State = { error: null };

  static getDerivedStateFromError(error: Error): State {
    return { error };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("[BoloSakhi] UI error:", error, info.componentStack);
  }

  componentDidUpdate(prev: Props) {
    if (this.state.error && prev.resetKey !== this.props.resetKey) this.setState({ error: null });
  }

  private retry = () => {
    if (this.props.fullPage) window.location.reload();
    else this.setState({ error: null });
  };

  render() {
    if (!this.state.error) return this.props.children;
    return (
      <div
        role="alert"
        className={`flex flex-col items-center gap-3 rounded-3xl border border-amber-200 bg-amber-50 p-6 text-center text-amber-900 ${
          this.props.fullPage ? "m-6 mx-auto max-w-md" : ""
        }`}
      >
        <span className="text-3xl" aria-hidden>⚠️</span>
        <p className="font-medium">{this.props.message}</p>
        <button className="btn-soft" onClick={this.retry}>{this.props.retryLabel}</button>
      </div>
    );
  }
}
