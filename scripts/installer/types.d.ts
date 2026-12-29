export type Scope = 'user' | 'project';
export type UnitKind = 'dir' | 'sync-dir';
export type ExistingMode = 'unmanaged' | 'update';

export interface Context {
  scope: Scope;
  base: string;
  repo: string;
  providers: string[];
  providerDir(id: string): string;
}

export interface Group { id: string; note?: string; default?: boolean; }
export interface Item {
  id: string;
  description: string;
  group?: string;
  default?: boolean;
  /** When some items of the installer admit fewer scopes than others. A copy in the other scope is warned about. */
  scopes?: Scope[];
  /** Overrides the one of the installer. */
  existing?: ExistingMode;
  /** false: a run that installs only this kind of item does not suggest --uninstall. */
  allowUninstall?: boolean;
  /** Its folders for an agent only work together: if one cannot be written, the run ends with an error. */
  together?: boolean;
}

export interface Unit {
  item: string;
  provider?: string;
  kind: UnitKind;
  src: string;
  dest: string;
  exclude?: string[];
  preserve?: string[];
}

export interface Installer {
  id: string;
  label: string;
  scopes: Scope[];
  /** Assumed when no flag gives one. It is asked only if every selected item admits another. */
  defaultScope?: Scope;
  providers: string[];
  groups?: Group[];
  allowEmptyProviders?: boolean;
  allowSelf?: boolean;
  allowUninstall?: boolean;
  existing?: ExistingMode;
  items(): Item[];
  units(item: Item, ctx: Context): Unit[];
  /** `upToDate`: the items were already installed and identical. */
  nextSteps?(ctx: Context, items: Item[], opts?: { upToDate?: boolean }): string[];
}
