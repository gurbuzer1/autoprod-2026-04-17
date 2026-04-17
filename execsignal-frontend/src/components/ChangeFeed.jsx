import React from 'react';
import ChangeCard from './ChangeCard';

export default function ChangeFeed({ changes }) {
  return (
    <div className="space-y-4">
      {changes.map((change) => (
        <ChangeCard key={change.id} change={change} />
      ))}
    </div>
  );
}
