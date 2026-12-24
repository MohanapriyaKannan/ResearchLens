
import { useState } from "react";

const API_URL = "http://127.0.0.1:8000";

function Auth({ onAuthenticated }) {
    const [isLogin, setIsLogin] = useState(true);
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    async function handleSubmit(event) {
        event.preventDefault();

        setError("");

        if (!email.trim() || !password) {
            setError("Please enter your email and password.");
            return;
        }

        setLoading(true);

        try {
            const endpoint = isLogin ? "/login" : "/register";

            const response = await fetch(`${API_URL}${endpoint}`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    email: email.trim(),
                    password,
                }),
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || data.message || "Authentication failed."
                );
            }

            if (!data.access_token || !data.user) {
                throw new Error("The server returned an invalid authentication response.");
            }

            onAuthenticated({
                token: data.access_token,
                user: data.user,
            });
        } catch (err) {
            setError(err.message || "Could not connect to ResearchLens.");
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="min-h-screen bg-[#09090b] text-zinc-100 flex items-center justify-center p-5">
            <div className="w-full max-w-md">

                <div className="text-center mb-8">
                    <div className="w-14 h-14 mx-auto rounded-2xl bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-2xl text-blue-400">
                        ◈
                    </div>

                    <h1 className="text-3xl font-bold text-blue-400 mt-5">
                        ResearchLens
                    </h1>

                    <p className="text-sm text-zinc-500 mt-2">
                        Your AI-powered research workspace
                    </p>
                </div>

                <div className="bg-zinc-900 border border-zinc-800 rounded-2xl p-7 shadow-xl">

                    <div className="mb-7">
                        <h2 className="text-xl font-semibold">
                            {isLogin ? "Welcome back" : "Create your account"}
                        </h2>

                        <p className="text-sm text-zinc-500 mt-2">
                            {isLogin
                                ? "Sign in to continue your research."
                                : "Create an account to start exploring research."}
                        </p>
                    </div>

                    <form onSubmit={handleSubmit} className="space-y-5">

                        <div>
                            <label className="block text-sm text-zinc-400 mb-2">
                                Email address
                            </label>

                            <input
                                type="email"
                                value={email}
                                onChange={(event) => setEmail(event.target.value)}
                                placeholder="you@example.com"
                                autoComplete="email"
                                required
                                className="w-full bg-zinc-950 border border-zinc-800 rounded-lg px-4 py-3 text-sm outline-none focus:border-blue-500"
                            />
                        </div>

                        <div>
                            <label className="block text-sm text-zinc-400 mb-2">
                                Password
                            </label>

                            <input
                                type="password"
                                value={password}
                                onChange={(event) => setPassword(event.target.value)}
                                placeholder="Enter your password"
                                autoComplete={isLogin ? "current-password" : "new-password"}
                                required
                                className="w-full bg-zinc-950 border border-zinc-800 rounded-lg px-4 py-3 text-sm outline-none focus:border-blue-500"
                            />
                        </div>

                        {error && (
                            <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-3">
                                <p className="text-sm text-red-400">{error}</p>
                            </div>
                        )}

                        <button
                            type="submit"
                            disabled={loading}
                            className="w-full bg-blue-600 hover:bg-blue-500 disabled:bg-zinc-700 rounded-lg py-3 text-sm font-medium transition"
                        >
                            {loading
                                ? "Please wait..."
                                : isLogin
                                    ? "Sign In →"
                                    : "Create Account →"}
                        </button>

                    </form>

                    <div className="border-t border-zinc-800 mt-7 pt-6 text-center">
                        <p className="text-sm text-zinc-500">
                            {isLogin
                                ? "Don't have an account?"
                                : "Already have an account?"}

                            <button
                                type="button"
                                onClick={() => {
                                    setIsLogin(!isLogin);
                                    setError("");
                                }}
                                className="text-blue-400 hover:text-blue-300 ml-2 font-medium"
                            >
                                {isLogin ? "Register" : "Sign in"}
                            </button>
                        </p>
                    </div>

                </div>

                <p className="text-center text-xs text-zinc-600 mt-7">
                    ResearchLens · Evidence-driven research intelligence
                </p>

            </div>
        </div>
    );
}

export default Auth;
