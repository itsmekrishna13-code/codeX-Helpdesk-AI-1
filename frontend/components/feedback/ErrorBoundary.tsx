"use client";
import { Component, type ReactNode } from "react";
import { Button } from "@/components/ui/Button";

interface State { failed: boolean }

export class ErrorBoundary extends Component<{ children: ReactNode }, State> {
  state: State = { failed: false };
  static getDerivedStateFromError(): State { return { failed: true }; }
  componentDidCatch(error: unknown) { if (process.env.NODE_ENV !== "production") console.error(error); }
  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <div role="alert" className="mx-auto max-w-md px-4 py-20 text-center">
        <h1 className="text-xl font-semibold">Something went wrong</h1>
        <p className="mt-2 text-muted">This part of the page crashed. Try again.</p>
        <Button className="mt-5" onClick={() => this.setState({ failed: false })}>Try again</Button>
      </div>
    );
  }
}
