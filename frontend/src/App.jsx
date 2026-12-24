
import { useEffect, useState } from "react";
import Auth from "./Auth";
import Workspace from "./Workspace";

function App() {
    const [session, setSession] = useState(() => ({
        token: sessionStorage.getItem("researchlens_token"),
        user: JSON.parse(
            sessionStorage.getItem("researchlens_user") || "null"
        ),
    }));

    const [authReady, setAuthReady] = useState(false);

    function handleAuthenticated(data) {
        sessionStorage.setItem("researchlens_token", data.token);
        sessionStorage.setItem(
            "researchlens_user",
            JSON.stringify(data.user)
        );

        setAuthReady(false);

        setSession({
            token: data.token,
            user: data.user,
        });
    }

    function handleLogout() {
        sessionStorage.removeItem("researchlens_token");
        sessionStorage.removeItem("researchlens_user");

        setAuthReady(false);

        setSession({
            token: null,
            user: null,
        });
    }

    useEffect(() => {
        if (!session.token) {
            setAuthReady(false);
            return;
        }

        const originalFetch = window.fetch;

        window.fetch = function (resource, options = {}) {
            const url =
                typeof resource === "string"
                    ? resource
                    : resource instanceof URL
                        ? resource.href
                        : resource.url;

            const isResearchLensAPI =
                url.startsWith("http://127.0.0.1:8000/") ||
                url.startsWith("http://localhost:8000/");

            if (!isResearchLensAPI) {
                return originalFetch.call(this, resource, options);
            }

            const headers = new Headers(
                options.headers ||
                (resource instanceof Request ? resource.headers : undefined)
            );

            headers.set("Authorization", `Bearer ${session.token}`);

            return originalFetch.call(this, resource, {
                ...options,
                headers,
            });
        };

        setAuthReady(true);

        return () => {
            window.fetch = originalFetch;
        };
    }, [session.token]);

    if (!session.token || !session.user) {
        return <Auth onAuthenticated={handleAuthenticated} />;
    }

    if (!authReady) {
        return (
            <div className="min-h-screen bg-[#09090b] text-zinc-300 flex items-center justify-center">
                Preparing your ResearchLens workspace...
            </div>
        );
    }

    return (
        <>
            <div className="bg-[#09090b] border-b border-zinc-800 px-5 py-3 flex justify-between items-center">
                <div className="text-sm text-zinc-400">
                    Signed in as{" "}
                    <span className="text-blue-400">
                        {session.user.email}
                    </span>
                </div>

                <button
                    onClick={handleLogout}
                    className="text-sm text-zinc-400 hover:text-red-400 border border-zinc-700 hover:border-red-500/40 rounded-lg px-4 py-2"
                >
                    Sign out
                </button>
            </div>

            <Workspace
                token={session.token}
                user={session.user}
                onLogout={handleLogout}
            />
        </>
    );
}

export default App;
