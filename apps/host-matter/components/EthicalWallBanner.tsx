"use client";

interface EthicalWallBannerProps {
  wallGroup: string;
  userAuthorised: boolean;
  matterId: string;
}

export function EthicalWallBanner({
  wallGroup,
  userAuthorised,
  matterId,
}: EthicalWallBannerProps) {
  if (userAuthorised) {
    return (
      <div className="rounded-lg border border-limes-teal/30 bg-limes-teal/5 p-3 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-limes-teal">&#128274;</span>
          <div>
            <p className="text-xs font-semibold text-limes-teal">
              Wall Group: {wallGroup}
            </p>
            <p className="text-[10px] text-gray-500">
              You have authorised access to matter {matterId}
            </p>
          </div>
        </div>
        <span className="px-2 py-0.5 rounded-full text-[10px] bg-limes-green/10 text-limes-green font-mono">
          AUTHORISED
        </span>
      </div>
    );
  }

  return (
    <div className="rounded-lg border-2 border-limes-maroon/50 bg-limes-maroon/5 p-4 flex items-center justify-between">
      <div className="flex items-center gap-2">
        <span className="text-limes-maroon text-lg">&#9888;</span>
        <div>
          <p className="text-sm font-semibold text-limes-maroon">
            ACCESS DENIED — Ethical Wall
          </p>
          <p className="text-xs text-limes-maroon/70">
            You are not a member of wall group {wallGroup}. Matter {matterId}{" "}
            is restricted.
          </p>
        </div>
      </div>
      <span className="px-2 py-0.5 rounded-full text-[10px] bg-limes-maroon/10 text-limes-maroon font-mono">
        DENIED
      </span>
    </div>
  );
}
