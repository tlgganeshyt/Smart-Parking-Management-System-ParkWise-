import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search } from 'lucide-react';

import { cn } from '../../utils/cn';
import { Input } from './input';

type SearchBoxProps = {
  placeholder?: string;
  className?: string;
};

export function SearchBox({ placeholder = 'Search parking lots, zones, or addresses...', className }: SearchBoxProps) {
  const navigate = useNavigate();
  const [query, setQuery] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    
    // Redirect to parking map page with search query parameter
    navigate(`/parking-map?search=${encodeURIComponent(query.trim())}`);
  };

  return (
    <form onSubmit={handleSubmit} className={cn('relative flex w-full items-center', className)}>
      <Search className="pointer-events-none absolute left-4 h-4 w-4 text-[rgb(var(--muted))]" />
      <Input 
        className="pl-11" 
        placeholder={placeholder} 
        value={query}
        onChange={(e) => setQuery(e.target.value)}
      />
    </form>
  );
}