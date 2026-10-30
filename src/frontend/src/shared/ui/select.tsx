import { Check, ChevronDown } from "lucide-react";
import { Select as RSelect } from "radix-ui";
import { cn } from "@/shared/lib/utils";
import { Field, describedBy, inputClass, useFieldIds, type FieldBaseProps } from "./field";

export interface SelectOption {
  value: string;
  label: string;
}

export interface SelectProps extends FieldBaseProps {
  options: SelectOption[];
  id?: string;
  value?: string;
  defaultValue?: string;
  onValueChange?: (value: string) => void;
  placeholder?: string;
  name?: string;
  disabled?: boolean;
}

export function Select({
  label,
  help,
  error,
  optional,
  className,
  id,
  options,
  placeholder,
  ...root
}: SelectProps) {
  const { fieldId, helpId } = useFieldIds(id);
  return (
    <Field {...{ label, help, error, optional, className, fieldId, helpId }}>
      <RSelect.Root {...root}>
        <RSelect.Trigger
          id={fieldId}
          className={cn(
            inputClass,
            "flex items-center justify-between gap-2 text-left data-[placeholder]:text-ink-muted",
          )}
          {...describedBy({ label, help, error }, helpId)}
        >
          <RSelect.Value placeholder={placeholder} />
          <RSelect.Icon className="text-ink-muted">
            <ChevronDown className="size-4" aria-hidden />
          </RSelect.Icon>
        </RSelect.Trigger>
        <RSelect.Portal>
          <RSelect.Content
            position="popper"
            sideOffset={4}
            className="z-50 max-h-[var(--radix-select-content-available-height)] min-w-[var(--radix-select-trigger-width)] overflow-hidden rounded-lg border border-line bg-surface-raised p-1 shadow-overlay"
          >
            <RSelect.Viewport>
              {options.map((o) => (
                <RSelect.Item
                  key={o.value}
                  value={o.value}
                  className="relative flex h-8 cursor-pointer select-none items-center rounded-md pl-2 pr-8 text-body text-ink outline-none data-[highlighted]:bg-surface-sunken data-[disabled]:opacity-45"
                >
                  <RSelect.ItemText>{o.label}</RSelect.ItemText>
                  <RSelect.ItemIndicator className="absolute right-2 text-forge-ink">
                    <Check className="size-4" aria-hidden />
                  </RSelect.ItemIndicator>
                </RSelect.Item>
              ))}
            </RSelect.Viewport>
          </RSelect.Content>
        </RSelect.Portal>
      </RSelect.Root>
    </Field>
  );
}
