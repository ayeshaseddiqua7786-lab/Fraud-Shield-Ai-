import React from 'react';

export default function ShieldLogo({ size = 36 }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 48 48"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-label="Fraud Shield AI Logo"
      className="shrink-0"
    >
      <path
        d="M24 4L7 11.2V22.8C7 33.4 14.2 42.6 24 45C33.8 42.6 41 33.4 41 22.8V11.2L24 4Z"
        fill="#0F1F3D"
        stroke="#2DD4BF"
        strokeWidth="2.4"
        strokeLinejoin="round"
      />
      <path
        d="M24 9.5L12 14.7V22.8C12 30.5 17.1 37.3 24 39.4C30.9 37.3 36 30.5 36 22.8V14.7L24 9.5Z"
        fill="#13294E"
        stroke="#38BDF8"
        strokeOpacity="0.45"
        strokeWidth="1.2"
      />
      <path
        d="M18.5 24.5L22.2 28.2L30 20.2"
        stroke="#2DD4BF"
        strokeWidth="3"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}
