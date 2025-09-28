import { useState, type FormEvent } from 'react';
import { Button, HStack, Input } from '@chakra-ui/react';

interface SearchBarProps {
  onSearch: (query: string) => Promise<void> | void;
  isSearching?: boolean;
}

export function SearchBar({ onSearch, isSearching = false }: SearchBarProps) {
  const [query, setQuery] = useState('');

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    if (!query.trim()) {
      return;
    }
    await onSearch(query.trim());
  };

  return (
    <HStack as="form" onSubmit={handleSubmit} spacing={2}>
      <Input
        placeholder="Search your notes semantically"
        value={query}
        onChange={(event) => setQuery(event.target.value)}
      />
      <Button type="submit" colorScheme="blue" isLoading={isSearching} loadingText="Searching">
        Search
      </Button>
    </HStack>
  );
}
